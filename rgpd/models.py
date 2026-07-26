from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class Consentimiento(models.Model):
    TIPO_CHOICES = [
        ('HOJA_ENCARGO', 'Hoja de Encargo Profesional'),
        ('RGPD', 'Consentimiento RGPD'),
        ('CESION_DATOS', 'Cesión de datos'),
        ('COMUNICACIONES', 'Comunicaciones comerciales'),
    ]
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('FIRMADO', 'Firmado'),
        ('RECHAZADO', 'Rechazado'),
        ('REVOCADO', 'Revocado'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='consentimientos',
                                verbose_name='Cliente')
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE')
    ip_firma = models.GenericIPAddressField('IP de firma', blank=True, null=True)
    fecha_firma = models.DateTimeField('Fecha firma', blank=True, null=True)
    pdf_documento = models.FileField('PDF Documento', upload_to='rgpd/consentimientos/%Y/',
                                     blank=True, null=True)
    metodo_firma = models.CharField('Método de firma', max_length=50, blank=True, null=True,
                                    help_text='OTP, email, presencial')
    fecha_revocacion = models.DateTimeField('Fecha revocación', blank=True, null=True)

    class Meta:
        verbose_name = 'Consentimiento'
        verbose_name_plural = 'Consentimientos'
        ordering = ['-fecha_firma']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente} - {self.get_estado_display()}'


class HojaEncargo(AuditableMixin):
    ESTADO_CHOICES = [
        ('BORRADOR', 'Borrador'),
        ('ENVIADA', 'Enviada al cliente'),
        ('FIRMADA', 'Firmada'),
        ('CANCELADA', 'Cancelada'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='hojas_encargo',
                                verbose_name='Cliente')
    numero = models.CharField('Número', max_length=50, unique=True)
    alcance_servicios = models.TextField('Alcance de los servicios')
    honorarios = models.DecimalField('Honorarios (€)', max_digits=10, decimal_places=2,
                                     blank=True, null=True)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='BORRADOR')
    pdf = models.FileField('PDF Hoja de Encargo', upload_to='rgpd/hojas_encargo/%Y/',
                           blank=True, null=True)
    fecha_firma = models.DateTimeField('Fecha firma', blank=True, null=True)
    vigente = models.BooleanField('Vigente', default=True)
    fecha_fin = models.DateField('Fecha fin', blank=True, null=True)

    class Meta:
        verbose_name = 'Hoja de Encargo'
        verbose_name_plural = 'Hojas de Encargo'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.numero} - {self.cliente}'


class SolicitudEjercicioDerecho(AuditableMixin):
    TIPO_CHOICES = [
        ('ACCESO', 'Derecho de Acceso'),
        ('RECTIFICACION', 'Derecho de Rectificación'),
        ('SUPRESION', 'Derecho de Supresión'),
        ('OPOSICION', 'Derecho de Oposición'),
        ('LIMITACION', 'Derecho de Limitación'),
        ('PORTABILIDAD', 'Derecho de Portabilidad'),
    ]
    ESTADO_CHOICES = [
        ('RECIBIDA', 'Recibida'),
        ('EN_TRAMITE', 'En trámite'),
        ('RESUELTA', 'Resuelta'),
        ('RECHAZADA', 'Rechazada'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='solicitudes_rgpd',
                                verbose_name='Cliente (ex-cliente)')
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='RECIBIDA')
    detalle_solicitud = models.TextField('Detalle de la solicitud')
    fecha_resolucion = models.DateTimeField('Fecha resolución', blank=True, null=True)
    respuesta = models.TextField('Respuesta', blank=True, null=True)
    datos_anonimizados = models.BooleanField('Datos anonimizados', default=False)
    fecha_anonimizacion = models.DateTimeField('Fecha anonimización', blank=True, null=True)

    class Meta:
        verbose_name = 'Solicitud RGPD'
        verbose_name_plural = 'Solicitudes RGPD'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente}'
