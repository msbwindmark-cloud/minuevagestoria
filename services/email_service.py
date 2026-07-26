"""
Servicio de envío de Email
Integración con django-anymail / SendGrid / SMTP
"""
from django.conf import settings
from django.core.mail import EmailMessage
from comunicaciones.models import HistorialComunicacion


def enviar_email(destinatario, asunto, cuerpo, adjuntos=None, cliente=None, plantilla=None):
    """
    Envía email y registra en el historial de comunicaciones
    """
    try:
        email = EmailMessage(
            subject=asunto,
            body=cuerpo,
            from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@minotaria.es',
            to=[destinatario],
        )
        email.content_subtype = 'html'

        if adjuntos:
            for adj in adjuntos:
                email.attach(adj.name, adj.read(), adj.content_type)

        enviado = email.send(fail_silently=False)

        if cliente:
            HistorialComunicacion.objects.create(
                cliente=cliente,
                canal='EMAIL',
                asunto=asunto,
                mensaje=cuerpo,
                destinatario=destinatario,
                estado='ENVIADO' if enviado else 'ERROR',
                plantilla_usada=plantilla,
            )

        return {'exito': bool(enviado), 'error': None}
    except Exception as e:
        if cliente:
            HistorialComunicacion.objects.create(
                cliente=cliente,
                canal='EMAIL',
                asunto=asunto,
                mensaje=cuerpo,
                destinatario=destinatario,
                estado='ERROR',
                error_msg=str(e),
                plantilla_usada=plantilla,
            )
        return {'exito': False, 'error': str(e)}
