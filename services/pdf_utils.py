"""
Servicio completo de generación de PDFs con WeasyPrint.
Facturas, presupuestos, informes, etiquetas, splits, merges.
"""
import re
import hashlib
import base64
from io import BytesIO
from pathlib import Path
from decimal import Decimal
from datetime import date

from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone

try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False

try:
    from PyPDF2 import PdfReader, PdfWriter
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import qrcode
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False


def generar_pdf_factura(factura) -> tuple:
    """Genera PDF de factura. Retorna (pdf_bytes, nombre_archivo)"""
    if not WEASYPRINT_AVAILABLE:
        raise RuntimeError('WeasyPrint no instalado. pip install weasyprint')

    iva_importe = (factura.base_imponible * factura.iva / Decimal('100')).quantize(Decimal('0.01'))
    irpf_importe = (factura.base_imponible * factura.irpf / Decimal('100')).quantize(Decimal('0.01')) if factura.irpf else Decimal('0')

    html = render_to_string('pdf/factura.html', {
        'factura': factura,
        'iva_importe': iva_importe,
        'irpf_importe': irpf_importe,
    })
    pdf_bytes = HTML(string=html).write_pdf()
    nombre = f'{factura.numero.replace("/", "-")}.pdf'
    return pdf_bytes, nombre


def generar_pdf_presupuesto(presupuesto) -> tuple:
    """Genera PDF de presupuesto. Retorna (pdf_bytes, nombre_archivo)"""
    if not WEASYPRINT_AVAILABLE:
        raise RuntimeError('WeasyPrint no instalado')

    iva_importe = Decimal('0')
    if presupuesto.base_imponible and presupuesto.iva:
        iva_importe = (presupuesto.base_imponible * presupuesto.iva / Decimal('100')).quantize(Decimal('0.01'))

    html = render_to_string('pdf/presupuesto.html', {
        'presupuesto': presupuesto,
        'iva_importe': iva_importe,
    })
    pdf_bytes = HTML(string=html).write_pdf()
    nombre = f'{presupuesto.numero.replace("/", "-")}.pdf'
    return pdf_bytes, nombre


def generar_pdf_informe(titulo, tabla=None, resumen=None, cliente=None, periodo=None, usuario=None) -> tuple:
    """Genera PDF de informe genérico. Retorna (pdf_bytes, nombre_archivo)"""
    if not WEASYPRINT_AVAILABLE:
        raise RuntimeError('WeasyPrint no instalado')

    html = render_to_string('pdf/informe.html', {
        'titulo': titulo,
        'tabla': tabla,
        'resumen': resumen,
        'cliente': str(cliente) if cliente else None,
        'periodo': periodo,
        'fecha': timezone.now(),
        'usuario': str(usuario) if usuario else 'Sistema',
    })
    pdf_bytes = HTML(string=html).write_pdf()
    nombre = f'{titulo.lower().replace(" ", "_")[:30]}.pdf'
    return pdf_bytes, nombre


def generar_qr_base64(datos: str, size: int = 200) -> str:
    """Genera QR en base64 para incrustar en PDF"""
    if not QR_AVAILABLE:
        return ''
    from io import BytesIO
    img = qrcode.make(datos)
    buf = BytesIO()
    img.save(buf, format='PNG')
    return base64.b64encode(buf.getvalue()).decode()


def split_pdf(pdf_bytes: bytes, paginas: list[tuple[int, int]]) -> list[bytes]:
    """Divide un PDF en múltiples documentos. paginas = [(inicio, fin), ...]"""
    if not PYPDF2_AVAILABLE:
        raise RuntimeError('PyPDF2 no instalado')
    reader = PdfReader(BytesIO(pdf_bytes))
    resultados = []
    for inicio, fin in paginas:
        writer = PdfWriter()
        for i in range(inicio - 1, min(fin, len(reader.pages))):
            writer.add_page(reader.pages[i])
        buf = BytesIO()
        writer.write(buf)
        resultados.append(buf.getvalue())
    return resultados


def merge_pdfs(pdfs: list[bytes]) -> bytes:
    """Une múltiples PDFs en uno solo"""
    if not PYPDF2_AVAILABLE:
        raise RuntimeError('PyPDF2 no instalado')
    writer = PdfWriter()
    for pdf in pdfs:
        reader = PdfReader(BytesIO(pdf))
        for page in reader.pages:
            writer.add_page(page)
    buf = BytesIO()
    writer.write(buf)
    return buf.getvalue()


def extraer_texto_pdf(pdf_bytes: bytes) -> str:
    """Extrae texto de un PDF"""
    if not PYPDF2_AVAILABLE:
        raise RuntimeError('PyPDF2 no instalado')
    reader = PdfReader(BytesIO(pdf_bytes))
    texto = ''
    for page in reader.pages:
        texto += (page.extract_text() or '') + '\n'
    return texto


# -- VALIDADORES -----------------------------------------------------------

def validar_nif(nif: str) -> bool:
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


def validar_iban(iban: str) -> bool:
    iban = iban.upper().replace(' ', '')
    if not iban.startswith('ES') or len(iban) != 24:
        return False
    iban_reorder = iban[4:] + iban[:4]
    iban_digits = ''.join(str(ord(c) - 55) if c.isalpha() else c for c in iban_reorder)
    return int(iban_digits) % 97 == 1


def generar_hash_verificacion(datos: str) -> str:
    return hashlib.sha256(datos.encode('utf-8')).hexdigest()


def calcular_importes(base_imponible, iva_pct=21.0, irpf_pct=0.0):
    iva = round(base_imponible * iva_pct / 100, 2)
    irpf = round(base_imponible * irpf_pct / 100, 2)
    total = round(base_imponible + iva - irpf, 2)
    return {'base_imponible': base_imponible, 'iva': iva, 'irpf': irpf, 'total': total}


def calcular_arancel_notarial(cuantia, num_folios=1, num_copias_autorizadas=1, num_copias_simples=0):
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
    for tramo in tramos:
        if len(tramo) == 2:
            if cuantia <= tramo[0]:
                honorarios = tramo[1]
                break
        else:
            if tramo[0] <= cuantia <= tramo[1]:
                honorarios = tramo[2]
                break
    else:
        honorarios = 1200.20 + (cuantia - 601012.10) * 0.001

    suplidos = num_folios * 0.15 + num_copias_autorizadas * 0.30 + num_copias_simples * 0.15
    iva = round((honorarios + suplidos) * 0.21, 2)
    total = round(honorarios + suplidos + iva, 2)
    return {'honorarios': round(honorarios, 2), 'suplidos': round(suplidos, 2), 'iva': iva, 'total': total}
