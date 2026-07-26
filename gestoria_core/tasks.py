"""
Tareas asíncronas Celery.
Ejecución en background: envío emails, WhatsApp, generación PDF, webhooks.
"""
from celery import shared_task
from django.utils import timezone
from django.core.files.base import ContentFile


@shared_task
def generar_pdf_factura_task(factura_id):
    """Genera PDF de factura en background y lo guarda"""
    from facturacion.models import Factura
    from services.pdf_utils import generar_pdf_factura
    try:
        factura = Factura.objects.get(id=factura_id)
        pdf_bytes, nombre = generar_pdf_factura(factura)
        factura.pdf.save(nombre, ContentFile(pdf_bytes))
        factura.save(update_fields=['pdf'])
        return f'PDF generado: {nombre}'
    except Exception as e:
        return f'Error: {e}'


@shared_task
def generar_pdf_presupuesto_task(presupuesto_id):
    """Genera PDF de presupuesto en background"""
    from presupuestos.models import Presupuesto
    from services.pdf_utils import generar_pdf_presupuesto
    try:
        presupuesto = Presupuesto.objects.get(id=presupuesto_id)
        pdf_bytes, nombre = generar_pdf_presupuesto(presupuesto)
        presupuesto.pdf.save(nombre, ContentFile(pdf_bytes))
        presupuesto.save(update_fields=['pdf'])
        return f'PDF generado: {nombre}'
    except Exception as e:
        return f'Error: {e}'


@shared_task
def enviar_email_task(destinatario, asunto, cuerpo, cliente_id=None, adjunto_ids=None):
    """Envía email en background"""
    from services.email_service import enviar_email
    from clientes.models import Cliente
    from documentos.models import Documento
    cliente = Cliente.objects.get(id=cliente_id) if cliente_id else None
    adjuntos = Documento.objects.filter(id__in=adjunto_ids) if adjunto_ids else None
    result = enviar_email(destinatario, asunto, cuerpo, adjuntos=adjuntos, cliente=cliente)
    return result


@shared_task
def enviar_whatsapp_task(destinatario, mensaje, cliente_id=None):
    """Envía WhatsApp en background"""
    from services.whatsapp_service import enviar_whatsapp
    from clientes.models import Cliente
    cliente = Cliente.objects.get(id=cliente_id) if cliente_id else None
    result = enviar_whatsapp(destinatario, mensaje, cliente=cliente)
    return result


@shared_task
def disparar_webhooks_task(evento, datos):
    """Dispara webhooks en background"""
    from services.webhooks_reales import disparar_webhook
    return disparar_webhook(evento, datos)


@shared_task
def enviar_recordatorios_vencimientos_task():
    """Tarea programada: envía recordatorios de vencimientos próximos"""
    from services.notificaciones import enviar_recordatorio_vencimientos
    return enviar_recordatorio_vencimientos()


@shared_task
def alertar_clientes_sin_actividad_task():
    """Tarea programada: detecta clientes sin actividad"""
    from services.notificaciones import alertar_clientes_sin_actividad
    return alertar_clientes_sin_actividad()


@shared_task
def procesar_ocr_documento_task(documento_id):
    """Procesa OCR sobre un documento subido"""
    from documentos.models import Documento
    from services.ocr import extraer_datos_dni, extraer_datos_factura
    try:
        doc = Documento.objects.get(id=documento_id)
        ruta = doc.archivo.path
        if doc.tipo == 'DNI':
            datos = extraer_datos_dni(ruta)
        else:
            datos = extraer_datos_factura(ruta)
        doc.descripcion = (doc.descripcion or '') + f'\n[OCR]: {datos.get("texto_extraido", "")[:200]}'
        doc.save(update_fields=['descripcion'])
        return f'OCR completado para {doc.id}'
    except Exception as e:
        return f'Error OCR: {e}'
