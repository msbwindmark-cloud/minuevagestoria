from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class PlantillaComunicacion(models.Model):
    CANAL_CHOICES = [
        ('EMAIL', 'Email'),
        ('WHATSAPP', 'WhatsApp'),
        ('AMBOS', 'Ambos'),
    ]
    nombre = models.CharField('Nombre', max_length=200)
    canal = models.CharField('Canal', max_length=10, choices=CANAL_CHOICES, default='EMAIL')
    asunto = models.CharField('Asunto', max_length=255, blank=True, null=True,
                              help_text='Para email')
    cuerpo = models.TextField('Cuerpo del mensaje',
                              help_text='Variables disponibles: {{cliente.nombre}}, {{cliente.nif}}, {{expediente.codigo}}, {{pagina_web}}')
    activo = models.BooleanField('Activo', default=True)

    class Meta:
        verbose_name = 'Plantilla de Comunicación'
        verbose_name_plural = 'Plantillas de Comunicaciones'

    def __str__(self):
        return self.nombre


class HistorialComunicacion(models.Model):
    CANAL_CHOICES = [
        ('EMAIL', 'Email'),
        ('WHATSAPP', 'WhatsApp'),
        ('TELEFONO', 'Teléfono'),
        ('PORTAL', 'Portal cliente'),
        ('OTRO', 'Otro'),
    ]
    ESTADO_CHOICES = [
        ('ENVIADO', 'Enviado'),
        ('ENTREGADO', 'Entregado'),
        ('LEIDO', 'Leído'),
        ('ERROR', 'Error'),
        ('PENDIENTE', 'Pendiente'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='comunicaciones',
                                verbose_name='Cliente')
    canal = models.CharField('Canal', max_length=10, choices=CANAL_CHOICES)
    asunto = models.CharField('Asunto', max_length=255, blank=True, null=True)
    mensaje = models.TextField('Mensaje')
    estado = models.CharField('Estado', max_length=10, choices=ESTADO_CHOICES, default='PENDIENTE')
    enviado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                    null=True, blank=True, verbose_name='Enviado por')
    fecha_envio = models.DateTimeField('Fecha envío', blank=True, null=True)
    fecha_lectura = models.DateTimeField('Fecha lectura', blank=True, null=True)
    error_msg = models.TextField('Mensaje de error', blank=True, null=True)
    adjuntos = models.ManyToManyField('documentos.Documento', blank=True,
                                      verbose_name='Adjuntos')
    plantilla_usada = models.ForeignKey(PlantillaComunicacion, on_delete=models.SET_NULL,
                                        null=True, blank=True, verbose_name='Plantilla usada')
    destinatario = models.CharField('Destinatario', max_length=255, help_text='Email o teléfono')

    class Meta:
        verbose_name = 'Historial de Comunicación'
        verbose_name_plural = 'Historial de Comunicaciones'
        ordering = ['-fecha_envio']

    def __str__(self):
        return f'{self.get_canal_display()} - {self.cliente} - {self.asunto}'


class CampaniaComunicacion(AuditableMixin):
    ESTADO_CHOICES = [
        ('BORRADOR', 'Borrador'),
        ('PROGRAMADA', 'Programada'),
        ('ENVIANDO', 'Enviando'),
        ('COMPLETADA', 'Completada'),
        ('CANCELADA', 'Cancelada'),
    ]
    nombre = models.CharField('Nombre', max_length=200)
    plantilla = models.ForeignKey(PlantillaComunicacion, on_delete=models.SET_NULL,
                                  null=True, verbose_name='Plantilla')
    clientes = models.ManyToManyField(Cliente, verbose_name='Clientes destino')
    canal = models.CharField('Canal', max_length=10, choices=PlantillaComunicacion.CANAL_CHOICES,
                             default='EMAIL')
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='BORRADOR')
    fecha_programada = models.DateTimeField('Fecha programada', blank=True, null=True)
    fecha_envio = models.DateTimeField('Fecha envío', blank=True, null=True)
    enviados = models.IntegerField('Enviados', default=0)
    exitosos = models.IntegerField('Exitosos', default=0)
    fallidos = models.IntegerField('Fallidos', default=0)

    class Meta:
        verbose_name = 'Campaña de Comunicación'
        verbose_name_plural = 'Campañas de Comunicaciones'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.nombre} - {self.get_estado_display()}'
