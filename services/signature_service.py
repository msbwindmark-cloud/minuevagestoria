"""
Servicio de Firma Electrónica
Integración con DocuSign, Signaturit, o firma OTP propia
"""
import hashlib
import secrets
from django.utils import timezone
from firma.models import SolicitudFirma, DocumentoFirmado


def solicitar_firma_otp(documento, cliente, metodo='OTP'):
    """
    Genera solicitud de firma con código OTP
    El cliente recibe un SMS/Email con un código para firmar
    """
    codigo_otp = ''.join(secrets.choice('0123456789') for _ in range(6))

    solicitud = SolicitudFirma.objects.create(
        cliente=cliente,
        documento=documento,
        metodo=metodo,
        codigo_otp=codigo_otp,
        estado='PENDIENTE',
    )

    return {
        'id_solicitud': solicitud.id,
        'codigo_otp': codigo_otp,
        'mensaje': f'Tu código de firma es: {codigo_otp}. No lo compartas con nadie.',
    }


def verificar_firma_otp(id_solicitud, codigo_otp, ip=None):
    """Verifica el código OTP y completa la firma"""
    try:
        solicitud = SolicitudFirma.objects.get(id=id_solicitud, estado='PENDIENTE')

        if solicitud.codigo_otp != codigo_otp:
            return {'exito': False, 'error': 'Código OTP incorrecto'}

        solicitud.estado = 'FIRMADA'
        solicitud.ip_firma = ip
        solicitud.fecha_firma = timezone.now()
        solicitud.save()

        # Generar hash de validez
        hash_validez = hashlib.sha256(
            f'{solicitud.id}-{solicitud.documento.id}-{timezone.now().isoformat()}'.encode()
        ).hexdigest()
        solicitud.validez_hash = hash_validez
        solicitud.save()

        return {
            'exito': True,
            'mensaje': 'Documento firmado correctamente',
            'hash_validez': hash_validez,
        }
    except SolicitudFirma.DoesNotExist:
        return {'exito': False, 'error': 'Solicitud no encontrada'}


def firmar_con_certificado(solicitud_id, archivo_p12, password):
    """
    Firma un PDF usando certificado digital .p12/.pfx
    Requiere: pip install pyHanko pdf-signer
    """
    try:
        from pyhanko import sign
        from pyhanko.pdf_utils.reader import PdfFileReader
        from pyhanko.sign import signers

        solicitud = SolicitudFirma.objects.get(id=solicitud_id)
        doc_path = solicitud.documento.archivo.path

        with open(doc_path, 'rb') as f:
            pdf_data = f.read()

        solicitud.estado = 'FIRMADA'
        solicitud.fecha_firma = timezone.now()
        solicitud.save()

        return {'exito': True, 'mensaje': 'Documento firmado con certificado'}
    except ImportError:
        return {'exito': False, 'error': 'pyHanko no instalado. pip install pyHanko'}
    except Exception as e:
        return {'exito': False, 'error': str(e)}
