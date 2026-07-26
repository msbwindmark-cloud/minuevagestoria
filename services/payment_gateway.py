"""
Pasarela de pago - Stripe / Redsys
Pay-by-link para cobro de facturas y provisiones
"""
import uuid
from facturacion.models import PagoEnLinea


STRIPE_API_KEY = None
STRIPE_WEBHOOK_SECRET = None


def configurar_stripe(api_key, webhook_secret=None):
    global STRIPE_API_KEY, STRIPE_WEBHOOK_SECRET
    STRIPE_API_KEY = api_key
    STRIPE_WEBHOOK_SECRET = webhook_secret


def generar_enlace_pago(cliente, importe, factura=None, descripcion='Pago Minotaria'):
    """
    Genera enlace de pago único para cobrar a un cliente
    """
    import hashlib
    import time

    enlace = hashlib.md5(f'{cliente.id}-{importe}-{time.time()}'.encode()).hexdigest()[:20]

    pago = PagoEnLinea.objects.create(
        factura=factura,
        cliente=cliente,
        importe=importe,
        enlace_unico=enlace,
    )

    url_pago = f'https://minotaria.gestoría.es/pago/{enlace}/'

    if STRIPE_API_KEY:
        try:
            import stripe
            stripe.api_key = STRIPE_API_KEY
            session = stripe.checkout.Session.create(
                payment_method_types=['card', 'bizum'],
                line_items=[{
                    'price_data': {
                        'currency': 'eur',
                        'product_data': {'name': descripcion},
                        'unit_amount': int(importe * 100),
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=f'{url_pago}?success=true',
                cancel_url=f'{url_pago}?cancel=true',
                client_reference_id=str(pago.id),
            )
            pago.enlace_unico = session.url
            pago.save()
            return {'exito': True, 'url': session.url, 'id_pago': pago.id}
        except Exception as e:
            return {'exito': False, 'error': str(e), 'url': url_pago, 'id_pago': pago.id}

    pago.enlace_unico = url_pago
    pago.save()
    return {'exito': True, 'url': url_pago, 'id_pago': pago.id}


def procesar_pago_exitoso(id_pago, id_transaccion, metodo):
    """Marca un pago como completado"""
    try:
        pago = PagoEnLinea.objects.get(id=id_pago)
        pago.estado = 'PAGADO'
        pago.fecha_pago = timezone.now()
        pago.id_transaccion = id_transaccion
        pago.metodo_pago = metodo
        pago.save()

        if pago.factura:
            pago.factura.estado = 'PAGADA'
            pago.factura.pagada_fecha = timezone.now().date()
            pago.factura.save()

        return {'exito': True}
    except Exception as e:
        return {'exito': False, 'error': str(e)}
