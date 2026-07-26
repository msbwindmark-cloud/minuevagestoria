from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from expedientes.models import Expediente
from django.conf import settings


class EnvioCertificado(AuditableMixin):
    TIPO_CHOICES = [
        ('BUROFAX', 'Burofax'),
        ('CERTIFICADA', 'Carta certificada'),
        ('NOTIFICACION', 'Notificación oficial'),
        ('OTRO', 'Otro'),
    ]
    ESTADO_CHOICES = [
        ('BORRADOR', 'Borrador'),
        ('ENVIADO', 'Enviado'),
        ('ENTREGADO', 'Entregado'),
        ('RECHAZADO', 'Rechazado'),
        ('ERROR', 'Error'),
    ]
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='envios',
                                verbose_name='Cliente')
    expediente = models.ForeignKey(Expediente, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='envios', verbose_name='Expediente')
    destinatario_nombre = models.CharField('Nombre destinatario', max_length=255)
    destinatario_direccion = models.TextField('Dirección destinatario')
    destinatario_email = models.EmailField('Email destinatario', blank=True, null=True)
    asunto = models.CharField('Asunto', max_length=255)
    contenido = models.TextField('Contenido')
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='BORRADOR')
    pdf_documento = models.FileField('PDF Documento', upload_to='envios/%Y/%m/', blank=True, null=True)
    codigo_seguimiento = models.CharField('Código seguimiento', max_length=100, blank=True, null=True)
    acuse_recibo = models.FileField('Acuse de recibo', upload_to='envios/acuses/%Y/',
                                    blank=True, null=True)
    fecha_envio = models.DateTimeField('Fecha envío', blank=True, null=True)
    fecha_entrega = models.DateTimeField('Fecha entrega', blank=True, null=True)
    coste = models.DecimalField('Coste (€)', max_digits=8, decimal_places=2, blank=True, null=True)
    enviado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                    null=True, blank=True, verbose_name='Enviado por')

    class Meta:
        verbose_name = 'Envío Certificado'
        verbose_name_plural = 'Envíos Certificados'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.destinatario_nombre} - {self.get_estado_display()}'
