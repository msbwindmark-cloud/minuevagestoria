"""
OCR - Lectura automática de DNI, Facturas, Escrituras
Integración con Tesseract / EasyOCR
"""
import re


def extraer_datos_dni(path_imagen):
    """
    Extrae datos de un DNI/NIF usando OCR
    Requiere: pip install easyocr
    Retorna dict con {numero, nombre, fecha_nacimiento, valido}
    """
    try:
        import easyocr
        reader = easyocr.Reader(['es'])
        results = reader.readtext(path_imagen, detail=0)
        texto_completo = ' '.join(results)

        datos = {
            'numero': None,
            'nombre': None,
            'fecha_nacimiento': None,
            'valido': False,
            'texto_extraido': texto_completo,
        }

        dni_match = re.search(r'\b(\d{8}[A-Z])\b', texto_completo.upper())
        if dni_match:
            datos['numero'] = dni_match.group(1)
            datos['valido'] = True

        nie_match = re.search(r'\b([XYZ]\d{7}[A-Z])\b', texto_completo.upper())
        if nie_match:
            datos['numero'] = nie_match.group(1)
            datos['valido'] = True

        return datos
    except ImportError:
        return {'error': 'easyocr no instalado. Ejecuta: pip install easyocr', 'valido': False}
    except Exception as e:
        return {'error': str(e), 'valido': False}


def extraer_datos_factura(path_imagen):
    """
    Extrae datos de una factura: NIF emisor, total, IVA, fecha
    """
    try:
        import easyocr
        reader = easyocr.Reader(['es'])
        results = reader.readtext(path_imagen, detail=0)
        texto = ' '.join(results)

        datos = {
            'nif_emisor': None,
            'total': None,
            'base': None,
            'iva': None,
            'fecha': None,
            'texto_extraido': texto,
        }

        total_match = re.search(r'(?:TOTAL|IMPORTE)\s*:?\s*(\d+[.,]\d{2})\s*€', texto.upper())
        if total_match:
            datos['total'] = total_match.group(1).replace(',', '.')

        nif_match = re.search(r'\b(\d{8}[A-Z])\b', texto.upper())
        if nif_match:
            datos['nif_emisor'] = nif_match.group(1)

        fecha_match = re.search(r'(\d{2}[/-]\d{2}[/-]\d{4})', texto)
        if fecha_match:
            datos['fecha'] = fecha_match.group(1)

        return datos
    except ImportError:
        return {'error': 'easyocr no instalado'}
    except Exception as e:
        return {'error': str(e)}
