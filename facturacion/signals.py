from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Factura


@receiver(post_save, sender=Factura)
def factura_post_save(sender, instance, created, **kwargs):
    """Auto-genera PDF y hash cuando se crea una factura"""
    from services.pdf_utils import generar_hash_verificacion

    if created and not instance.hash_verificacion:
        raw = f'{instance.numero}{instance.base_imponible}{instance.total}{instance.cliente.nif_cif}{instance.fecha_emision}'
        instance.hash_verificacion = generar_hash_verificacion(raw)
        Factura.objects.filter(pk=instance.pk).update(hash_verificacion=instance.hash_verificacion)

    # Disparar webhook
    from services.webhooks_reales import disparar_webhook
    try:
        disparar_webhook(
            'factura.creada' if created else 'factura.actualizada',
            {'id': instance.id, 'numero': instance.numero, 'cliente': instance.cliente.nombre_razon_social,
             'total': str(instance.total), 'estado': instance.estado}
        )
    except Exception:
        pass
