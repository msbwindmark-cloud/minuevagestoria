"""
Servicio de Webhooks - Integración con Zapier/Make y sistemas externos
"""
import json
import requests
import hmac
import hashlib
from django.utils import timezone
from automatizaciones.models import WebhookEndpoint, LogAutomatizacion


def disparar_webhook(evento, datos):
    """
    Dispara todos los webhooks registrados para un evento
    Eventos: expediente.finalizado, factura.pagada, cliente.creado, etc.
    """
    webhooks = WebhookEndpoint.objects.filter(evento=evento, activo=True)
    resultados = []

    for webhook in webhooks:
        try:
            payload = json.dumps({
                'evento': evento,
                'timestamp': timezone.now().isoformat(),
                'datos': datos,
            })

            headers = {'Content-Type': 'application/json'}

            if webhook.secreto:
                firma = hmac.new(
                    webhook.secreto.encode(),
                    payload.encode(),
                    hashlib.sha256
                ).hexdigest()
                headers['X-Webhook-Signature'] = firma

            response = requests.post(
                webhook.url,
                data=payload,
                headers=headers,
                timeout=30,
            )

            exito = 200 <= response.status_code < 300

            LogAutomatizacion.objects.create(
                webhook=webhook,
                resultado='EXITO' if exito else 'ERROR',
                mensaje=f'HTTP {response.status_code}: {response.text[:200]}',
            )

            webhook.ultimo_envio = timezone.now()
            if not exito:
                webhook.ultimo_error = response.text[:500]
            webhook.save()

            resultados.append({
                'webhook': webhook.nombre,
                'exito': exito,
                'status_code': response.status_code,
            })

        except Exception as e:
            LogAutomatizacion.objects.create(
                webhook=webhook,
                resultado='ERROR',
                mensaje=str(e),
            )
            webhook.ultimo_error = str(e)
            webhook.save()
            resultados.append({'webhook': webhook.nombre, 'exito': False, 'error': str(e)})

    return resultados


def registrar_evento_webhook(evento, datos):
    """Registra un evento entrante desde un webhook externo"""
    from automatizaciones.models import LogAutomatizacion

    LogAutomatizacion.objects.create(
        resultado='AVISO',
        mensaje=f'Webhook entrante: {evento} - {json.dumps(datos)[:200]}',
    )
    return {'exito': True}
