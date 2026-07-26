from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Expediente


@receiver(post_save, sender=Expediente)
def expediente_post_save(sender, instance, created, **kwargs):
    """Dispara webhook al crear/actualizar expediente"""
    from services.webhooks_reales import disparar_webhook
    try:
        disparar_webhook(
            'expediente.creado' if created else 'expediente.actualizado',
            {'id': instance.id, 'codigo': instance.codigo, 'cliente': instance.cliente.nombre_razon_social,
             'estado': instance.estado, 'tipo_tramite': instance.tipo_tramite}
        )
    except Exception:
        pass
