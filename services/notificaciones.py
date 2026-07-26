"""
Servicio de notificaciones - Email y WhatsApp
Preparado para integrar django-anymail, twilio, etc.
"""
from comunicaciones.models import HistorialComunicacion, PlantillaComunicacion, CampaniaComunicacion
from clientes.models import Cliente
from django.utils import timezone


def renderizar_plantilla(plantilla, cliente, **kwargs):
    """Reemplaza variables en plantilla con datos del cliente"""
    variables = {
        'cliente.nombre': cliente.nombre_razon_social,
        'cliente.nif': cliente.nif_cif,
        'cliente.email': cliente.email or '',
        'cliente.telefono': cliente.telefono or '',
        'pagina_web': 'https://minotaria.gestoría.es',
        'gestiona.nombre': 'Minotaria',
    }
    variables.update(kwargs)

    cuerpo = plantilla.cuerpo
    for key, value in variables.items():
        cuerpo = cuerpo.replace('{{' + key + '}}', str(value))

    asunto = plantilla.asunto or ''
    for key, value in variables.items():
        asunto = asunto.replace('{{' + key + '}}', str(value))

    return asunto, cuerpo


def registrar_comunicacion(cliente, canal, asunto, mensaje, destinatario, **kwargs):
    """Registra envío en el historial de comunicaciones"""
    return HistorialComunicacion.objects.create(
        cliente=cliente,
        canal=canal,
        asunto=asunto,
        mensaje=mensaje,
        destinatario=destinatario,
        estado='PENDIENTE',
        **kwargs
    )


def enviar_recordatorio_vencimientos():
    """Envía recordatorios de vencimientos próximos"""
    from calendario_fiscal.models import Vencimiento, AlertaFiscal
    from datetime import timedelta
    from django.utils import timezone

    hoy = timezone.now().date()
    proximos = Vencimiento.objects.filter(
        estado='PENDIENTE',
        fecha_limite__gte=hoy,
        fecha_limite__lte=hoy + timedelta(days=7),
    )

    for vencimiento in proximos:
        cliente = vencimiento.cliente
        if cliente.notificar_email:
            registrar_comunicacion(
                cliente=cliente,
                canal='EMAIL',
                asunto=f'Recordatorio: {vencimiento.nombre}',
                mensaje=f'Hola {cliente.nombre_razon_social},\n\nTe recordamos que el {vencimiento.fecha_limite} vence {vencimiento.nombre}.',
                destinatario=cliente.email or '',
            )


def alertar_clientes_sin_actividad():
    """Detecta clientes sin facturas subidas en el trimestre"""
    from calendario_fiscal.models import AlertaFiscal
    from facturacion.models import Factura
    from datetime import timedelta
    from django.utils import timezone

    inicio_trimestre = timezone.now().date() - timedelta(days=90)
    clientes_sin_facturas = Cliente.objects.filter(
        is_active=True,
        tipo__in=['AUTONOMO', 'PYME'],
    ).exclude(
        facturas__fecha_emision__gte=inicio_trimestre
    )

    for cliente in clientes_sin_facturas:
        AlertaFiscal.objects.create(
            cliente=cliente,
            tipo='SIN_ACTIVIDAD',
            severidad='MEDIA',
            mensaje=f'{cliente.nombre_razon_social} no ha registrado facturas este trimestre.',
        )
