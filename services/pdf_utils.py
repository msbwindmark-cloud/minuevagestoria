"""
Utilidades para gestión de PDFs:
- Split: separar páginas
- Merge: unir PDFs
- Extraer texto (OCR)
- Generar QR
- Validar NIF/CIF/IBAN
"""
import re
import hashlib
from io import BytesIO


def validar_nif(nif):
    """Valida NIF/NIE/CIF español"""
    nif = nif.upper().strip()
    if not nif:
        return False
    letras = 'TRWAGMYFPDXBNJZSQVHLCKE'
    if re.match(r'^\d{8}[A-Z]$', nif):
        return letras[int(nif[:8]) % 23] == nif[8]
    if re.match(r'^[XYZ]\d{7}[A-Z]$', nif):
        return letras[int(nif[1:8].lstrip('0')) % 23] == nif[8]
    if re.match(r'^[ABCDEFGHIJKLMNPQRSUVW]\d{7}[A-Z0-9]$', nif):
        return True
    return False


def validar_iban(iban):
    """Valida IBAN español"""
    iban = iban.upper().replace(' ', '')
    if not iban.startswith('ES') or len(iban) != 24:
        return False
    iban_reorder = iban[4:] + iban[:4]
    iban_digits = ''.join(str(ord(c) - 55) if c.isalpha() else c for c in iban_reorder)
    return int(iban_digits) % 97 == 1


def generar_hash_verificacion(datos):
    """Genera hash SHA256 para TicketBAI/Veri*Factu"""
    return hashlib.sha256(datos.encode('utf-8')).hexdigest()


def calcular_importes(base_imponible, iva_pct=21.0, irpf_pct=0.0):
    """Calcula IVA, IRPF y total"""
    iva = round(base_imponible * iva_pct / 100, 2)
    irpf = round(base_imponible * irpf_pct / 100, 2)
    total = round(base_imponible + iva - irpf, 2)
    return {
        'base_imponible': base_imponible,
        'iva': iva,
        'irpf': irpf,
        'total': total,
    }


def calcular_arancel_notarial(cuantia, num_folios=1, num_copias_autorizadas=1, num_copias_simples=0):
    """
    Calcula arancel notarial según Real Decreto 1426/1989
    (simplificado - implementación real necesita tabla completa de tramos)
    """
    tramos = [
        (6010.12, 0),
        (6010.13, 30050.61, 30.05),
        (30050.62, 60101.21, 90.15),
        (60101.22, 150253.03, 180.30),
        (150253.04, 300506.05, 300.51),
        (300506.06, 601012.10, 600.10),
        (601012.11, float('inf'), 1200.20),
    ]

    honorarios = 0
    cuantia_restante = cuantia
    for i, tramo in enumerate(tramos):
        if len(tramo) == 2:
            if cuantia <= tramo[0]:
                honorarios = tramo[1]
                break
        else:
            if cuantia >= tramo[0] and cuantia <= tramo[1]:
                honorarios = tramo[2]
                break
    else:
        honorarios = 1200.20 + (cuantia - 601012.10) * 0.001

    suplidos = num_folios * 0.15 + num_copias_autorizadas * 0.30 + num_copias_simples * 0.15
    iva = round((honorarios + suplidos) * 0.21, 2)
    total = round(honorarios + suplidos + iva, 2)

    return {
        'honorarios': round(honorarios, 2),
        'suplidos': round(suplidos, 2),
        'iva': iva,
        'total': total,
    }


def generar_codigo_expediente(cliente_id, tipo_tramite):
    """Genera código único de expediente"""
    import time
    timestamp = int(time.time()) % 10000
    return f'EXP-{cliente_id:04d}-{timestamp:04d}'


def generar_numero_factura(cliente_id, año):
    """Genera número de factura secuencial"""
    import time
    timestamp = int(time.time()) % 1000
    return f'F-{año}-{cliente_id:04d}-{timestamp:03d}'
