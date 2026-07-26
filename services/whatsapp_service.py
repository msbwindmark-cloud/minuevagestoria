"""
Servicio de envío de WhatsApp
Integración con Twilio / WATI / Meta Cloud API
"""
from comunicaciones.models import HistorialComunicacion


TWILIO_SID = None
TWILIO_TOKEN = None
TWILIO_WHATSAPP_NUMBER = None


def configurar_twilio(sid, token, numero):
    """Configurar credenciales Twilio"""
    global TWILIO_SID, TWILIO_TOKEN, TWILIO_WHATSAPP_NUMBER
    TWILIO_SID = sid
    TWILIO_TOKEN = token
    TWILIO_WHATSAPP_NUMBER = numero


def enviar_whatsapp(destinatario, mensaje, cliente=None, plantilla=None):
    """
    Envía WhatsApp usando Twilio
    Requiere: pip install twilio
    """
    if not all([TWILIO_SID, TWILIO_TOKEN, TWILIO_WHATSAPP_NUMBER]):
        if cliente:
            HistorialComunicacion.objects.create(
                cliente=cliente, canal='WHATSAPP', mensaje=mensaje,
                destinatario=destinatario, estado='ERROR',
                error_msg='Twilio no configurado. Usa services.whatsapp_service.configurar_twilio()',
            )
        return {'exito': False, 'error': 'Twilio no configurado'}

    try:
        from twilio.rest import Client
        client = Client(TWILIO_SID, TWILIO_TOKEN)

        message = client.messages.create(
            body=mensaje,
            from_=f'whatsapp:{TWILIO_WHATSAPP_NUMBER}',
            to=f'whatsapp:{destinatario}',
        )

        if cliente:
            HistorialComunicacion.objects.create(
                cliente=cliente, canal='WHATSAPP', asunto=mensaje[:100],
                mensaje=mensaje, destinatario=destinatario,
                estado='ENVIADO', plantilla_usada=plantilla,
            )

        return {'exito': True, 'sid': message.sid, 'error': None}
    except Exception as e:
        if cliente:
            HistorialComunicacion.objects.create(
                cliente=cliente, canal='WHATSAPP', mensaje=mensaje,
                destinatario=destinatario, estado='ERROR',
                error_msg=str(e), plantilla_usada=plantilla,
            )
        return {'exito': False, 'error': str(e)}
