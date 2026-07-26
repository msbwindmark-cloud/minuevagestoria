"""
Admin actions reutilizables: generar PDF, enviar email, enviar WhatsApp.
"""
from django.http import HttpResponse
from django.core.files.base import ContentFile


def descargar_pdf(modeladmin, request, queryset, label='elemento'):
    """Genera y descarga PDFs para los objetos seleccionados"""
    from services.pdf_utils import generar_pdf_factura, generar_pdf_presupuesto
    import zipfile
    from io import BytesIO

    buf = BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        for obj in queryset:
            try:
                if hasattr(obj, 'base_imponible'):  # es factura
                    pdf_bytes, nombre = generar_pdf_factura(obj)
                else:
                    pdf_bytes, nombre = generar_pdf_presupuesto(obj)
                zf.writestr(nombre, pdf_bytes)
            except Exception as e:
                zf.writestr(f'error_{obj.id}.txt', str(e))

    response = HttpResponse(buf.getvalue(), content_type='application/zip')
    response['Content-Disposition'] = f'attachment; filename="pdfs_{label}.zip"'
    return response
descargar_pdf.short_description = 'Descargar PDFs seleccionados'


def generar_pdf_y_guardar(modeladmin, request, queryset):
    """Genera PDF en background y lo guarda en el objeto"""
    from gestoria_core.tasks import generar_pdf_factura_task, generar_pdf_presupuesto_task

    count = 0
    for obj in queryset:
        if hasattr(obj, 'base_imponible'):
            generar_pdf_factura_task.delay(obj.id)
        else:
            generar_pdf_presupuesto_task.delay(obj.id)
        count += 1
    modeladmin.message_user(request, f'{count} PDFs en cola de generación.')
generar_pdf_y_guardar.short_description = 'Generar y guardar PDF (async)'


def enviar_por_email(modeladmin, request, queryset):
    """Envía los objetos seleccionados por email al cliente asociado"""
    from gestoria_core.tasks import enviar_email_task

    count = 0
    for obj in queryset:
        cliente = getattr(obj, 'cliente', None)
        if not cliente or not cliente.email:
            continue
        asunto = f'{obj._meta.verbose_name}: {str(obj)[:50]}'
        cuerpo = f'Hola {cliente.nombre_razon_social},<br>Adjuntamos {obj._meta.verbose_name}.<br>Un saludo.'
        enviar_email_task.delay(cliente.email, asunto, cuerpo, cliente.id)
        count += 1
    modeladmin.message_user(request, f'{count} emails en cola de envío.')
enviar_por_email.short_description = 'Enviar por email al cliente'


def enviar_por_whatsapp(modeladmin, request, queryset):
    """Envía WhatsApp al cliente con información del objeto"""
    from gestoria_core.tasks import enviar_whatsapp_task

    count = 0
    for obj in queryset:
        cliente = getattr(obj, 'cliente', None)
        if not cliente or not cliente.telefono:
            continue
        mensaje = f'Hola {cliente.nombre_razon_social}, su {obj._meta.verbose_name} ({str(obj)[:50]}) ya está disponible en Minotaria.'
        enviar_whatsapp_task.delay(cliente.telefono, mensaje, cliente.id)
        count += 1
    modeladmin.message_user(request, f'{count} WhatsApps en cola de envío.')
enviar_por_whatsapp.short_description = 'Notificar por WhatsApp'


def marcar_como_enviado_hacienda(modeladmin, request, queryset):
    """Marca facturas como enviadas a Hacienda (Veri*Factu)"""
    from django.utils import timezone
    from services.pdf_utils import generar_hash_verificacion

    count = 0
    for obj in queryset:
        if hasattr(obj, 'enviada_hacienda') and hasattr(obj, 'hash_verificacion'):
            obj.enviada_hacienda = True
            obj.fecha_envio_hacienda = timezone.now()
            if not obj.hash_verificacion:
                obj.hash_verificacion = generar_hash_verificacion(
                    f'{obj.numero}{obj.base_imponible}{obj.total}{obj.cliente.nif_cif}'
                )
            obj.save()
            count += 1
    modeladmin.message_user(request, f'{count} facturas marcadas como enviadas a Hacienda.')
marcar_como_enviado_hacienda.short_description = 'Marcar como enviado a Hacienda'
