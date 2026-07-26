"""
Parser de extractos bancarios Norma 43 / OFX
"""
import re
from datetime import datetime


def parsear_norma43(contenido):
    """
    Parsea un archivo Norma 43 y extrae los movimientos
    """
    movimientos = []
    lineas = contenido.split('\n') if isinstance(contenido, str) else contenido.decode('latin-1').split('\n')

    registro_cabecera = None
    registro_final = None

    for linea in lineas:
        if not linea.strip():
            continue

        tipo = linea[0:2] if len(linea) >= 2 else ''

        if tipo == '11':
            registro_cabecera = {
                'codigo_entidad': linea[2:6].strip(),
                'numero_cuenta': linea[10:30].strip(),
                'fecha_inicio': _parsear_fecha_norma43(linea[30:36]),
                'fecha_fin': _parsear_fecha_norma43(linea[36:42]),
                'saldo_inicial': _parsear_importe(linea[42:56]),
                'divisa': linea[56:59].strip(),
            }

        elif tipo in ('21', '22', '23', '24', '25', '26', '27', '28', '29'):
            movimiento = {
                'fecha_operacion': _parsear_fecha_norma43(linea[2:8]),
                'fecha_valor': _parsear_fecha_norma43(linea[8:14]),
                'concepto': linea[14:54].strip(),
                'importe': _parsear_importe(linea[54:68]),
                'signo': 'HABER' if linea[68:69] == 'H' else 'DEBE',
                'referencia': linea[69:83].strip(),
            }
            movimientos.append(movimiento)

        elif tipo == '88':
            registro_final = {
                'total_debe': _parsear_importe(linea[2:16]),
                'total_haber': _parsear_importe(linea[16:30]),
                'saldo_final': _parsear_importe(linea[30:44]),
            }

    return {
        'cabecera': registro_cabecera,
        'movimientos': movimientos,
        'registro_final': registro_final,
        'total_movimientos': len(movimientos),
    }


def _parsear_fecha_norma43(cadena):
    """Convierte DDMMAA a date"""
    try:
        dia, mes, anio = int(cadena[0:2]), int(cadena[2:4]), int(cadena[4:6])
        anio += 2000 if anio < 50 else 1900
        return datetime(anio, mes, dia).date()
    except (ValueError, IndexError):
        return None


def _parsear_importe(cadena):
    """Convierte cadena de importe Norma 43 a decimal"""
    try:
        cadena = cadena.strip()
        if not cadena:
            return 0
        signo = -1 if cadena.endswith('-') else 1
        cadena = cadena.replace('-', '').replace('+', '')
        entero = cadena[:-2] if len(cadena) > 2 else '0'
        decimal = cadena[-2:]
        return signo * float(f'{entero}.{decimal}')
    except (ValueError, IndexError):
        return 0


def parsear_ofx(contenido):
    """Parsea archivo OFX/QFX"""
    movimientos = []
    registro_actual = {}

    lineas = contenido.split('\n') if isinstance(contenido, str) else contenido.decode('latin-1').split('\n')

    for linea in lineas:
        linea = linea.strip()
        if not linea:
            continue

        if '<STMTTRN>' in linea:
            registro_actual = {}
        elif '</STMTTRN>' in linea:
            if registro_actual:
                movimientos.append(registro_actual)
                registro_actual = {}
        elif '<TRNTYPE>' in linea:
            registro_actual['tipo'] = linea.split('>')[1].split('<')[0] if '>' in linea else ''
        elif '<DTPOSTED>' in linea:
            fecha_str = linea.split('>')[1].split('<')[0] if '>' in linea else ''
            try:
                registro_actual['fecha'] = datetime.strptime(fecha_str[:8], '%Y%m%d').date()
            except (ValueError, IndexError):
                registro_actual['fecha'] = None
        elif '<TRNAMT>' in linea:
            try:
                registro_actual['importe'] = float(linea.split('>')[1].split('<')[0])
            except (ValueError, IndexError):
                registro_actual['importe'] = 0
        elif '<MEMO>' in linea:
            registro_actual['concepto'] = linea.split('>')[1].split('<')[0] if '>' in linea else ''

    return {
        'movimientos': movimientos,
        'total_movimientos': len(movimientos),
    }
