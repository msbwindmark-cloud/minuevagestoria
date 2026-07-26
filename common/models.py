from django.db import models
from django.conf import settings
from django.utils import timezone
import json


class AuditableMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(class)s_created'
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(class)s_updated'
    )

    class Meta:
        abstract = True


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('CREATE', 'Creación'),
        ('UPDATE', 'Modificación'),
        ('DELETE', 'Eliminación'),
        ('LOGIN', 'Inicio de sesión'),
        ('LOGOUT', 'Cierre de sesión'),
        ('VIEW', 'Visualización'),
        ('EXPORT', 'Exportación'),
        ('LOGIN_FAILED', 'Intento fallido de inicio de sesión'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Usuario'
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name='Acción')
    model_name = models.CharField(max_length=100, verbose_name='Modelo', blank=True, null=True)
    object_id = models.CharField(max_length=50, verbose_name='ID Objeto', blank=True, null=True)
    object_repr = models.CharField(max_length=255, verbose_name='Representación', blank=True, null=True)
    changes = models.TextField(verbose_name='Cambios', blank=True, null=True)
    ip_address = models.GenericIPAddressField(verbose_name='Dirección IP', blank=True, null=True)
    user_agent = models.TextField(verbose_name='User-Agent', blank=True, null=True)
    timestamp = models.DateTimeField(default=timezone.now, verbose_name='Fecha/Hora')

    class Meta:
        verbose_name = 'Registro de Auditoría'
        verbose_name_plural = 'Registros de Auditoría'
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.get_action_display()} - {self.model_name} - {self.timestamp.strftime("%d/%m/%Y %H:%M")}'
