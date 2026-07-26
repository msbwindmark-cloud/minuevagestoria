"""
Multi-oficina / Organización
Soporte para múltiples oficinas, franquicias o delegaciones
"""
from django.db import models
from django.conf import settings


class Organizacion(models.Model):
    nombre = models.CharField('Nombre', max_length=255)
    slug = models.SlugField(unique=True)
    logo = models.ImageField('Logo', upload_to='organizaciones/logos/', blank=True, null=True)
    dominio = models.CharField('Dominio personalizado', max_length=255, blank=True, null=True)
    colores = models.CharField('Colores personalizados (JSON)', max_length=500, blank=True, null=True,
                               help_text='{"primario": "#FFC107", "secundario": "#000"}')
    activo = models.BooleanField('Activo', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Organización'
        verbose_name_plural = 'Organizaciones'

    def __str__(self):
        return self.nombre


class Sustitucion(models.Model):
    """Delegación temporal de expedientes entre gestores"""
    gestor_origen = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                      related_name='sustituciones_origen', verbose_name='Gestor sustituido')
    gestor_destino = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                       related_name='sustituciones_destino', verbose_name='Gestor sustituto')
    fecha_inicio = models.DateField('Fecha inicio')
    fecha_fin = models.DateField('Fecha fin')
    motivo = models.CharField('Motivo', max_length=200, blank=True, null=True,
                              help_text='Ej: Vacaciones, Baja médica, Formación')
    activa = models.BooleanField('Activa', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Sustitución'
        verbose_name_plural = 'Sustituciones'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f'{self.gestor_origen} → {self.gestor_destino} ({self.fecha_inicio} - {self.fecha_fin})'

    def aplicar(self):
        """Reasigna expedientes del gestor_origen al gestor_destino"""
        from expedientes.models import Expediente
        count = Expediente.objects.filter(asignado_a=self.gestor_origen,
                                          estado__in=['PENDIENTE', 'EN_PROCESO', 'PENDIENTE_DOC']).update(
            asignado_a=self.gestor_destino
        )
        return count

    def revertir(self):
        """No podemos revertir automáticamente, pero desactivamos"""
        self.activa = False
        self.save()
