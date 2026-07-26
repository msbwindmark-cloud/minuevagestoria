from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from documentos.models import Documento
from django.conf import settings


class SolicitudFirma(AuditableMixin):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente de firma'),
        ('ENVIADA', 'Enviada al firmante'),
        ('FIRMADA', 'Firmada'),
        ('RECHAZADA', 'Rechazada'),
        ('CADUCADA', 'Caducada'),
    ]
    METODO_CHOICES = [
        ('OTP', 'Firma OTP/SMS'),
        ('EMAIL', 'Firma por email'),
        ('DOCUSIGN', 'DocuSign'),
        ('SIGNATURIT', 'Signaturit'),
        ('INTERNA', 'Firma interna (certificado)'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='solicitudes_firma',
                                verbose_name='Cliente')
    documento = models.ForeignKey(Documento, on_delete=models.CASCADE,
                                  verbose_name='Documento a firmar')
    metodo = models.CharField('Método', max_length=15, choices=METODO_CHOICES, default='OTP')
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE')
    codigo_otp = models.CharField('Código OTP', max_length=10, blank=True, null=True)
    enlace_firma = models.CharField('Enlace de firma', max_length=500, blank=True, null=True)
    ip_firma = models.GenericIPAddressField('IP de firma', blank=True, null=True)
    fecha_envio = models.DateTimeField('Fecha envío', blank=True, null=True)
    fecha_firma = models.DateTimeField('Fecha firma', blank=True, null=True)
    pdf_firmado = models.FileField('PDF Firmado', upload_to='firmas/firmados/%Y/',
                                   blank=True, null=True)
    certificado_usado = models.ForeignKey('clientes.CertificadoDigital', on_delete=models.SET_NULL,
                                          null=True, blank=True, verbose_name='Certificado usado')
    validez_hash = models.CharField('Hash de validez', max_length=128, blank=True, null=True)

    class Meta:
        verbose_name = 'Solicitud de Firma'
        verbose_name_plural = 'Solicitudes de Firma'
        ordering = ['-created_at']

    def __str__(self):
        return f'Firma {self.documento} - {self.get_estado_display()}'


class DocumentoFirmado(models.Model):
    solicitud = models.OneToOneField(SolicitudFirma, on_delete=models.CASCADE,
                                     related_name='documento_firmado', verbose_name='Solicitud')
    archivo = models.FileField('Archivo firmado', upload_to='firmas/documentos/%Y/')
    hash_sha256 = models.CharField('Hash SHA256', max_length=128)
    fecha_firma = models.DateTimeField(auto_now_add=True, verbose_name='Fecha firma')
    metadata_firma = models.TextField('Metadatos (JSON)', blank=True, null=True,
                                      help_text='IP, user-agent, certificado, etc.')

    class Meta:
        verbose_name = 'Documento Firmado'
        verbose_name_plural = 'Documentos Firmados'

    def __str__(self):
        return f'Firmado - {self.solicitud}'


class AutorizacionRepresentacion(AuditableMixin):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='autorizaciones',
                                verbose_name='Cliente')
    gestoria = models.CharField('Nombre gestoría', max_length=255)
    representante = models.CharField('Representante', max_length=255)
    alcance = models.TextField('Alcance de la representación',
                                help_text='Ej: Trámites ante AEAT, Seguridad Social, etc.')
    fecha_inicio = models.DateField('Fecha inicio')
    fecha_fin = models.DateField('Fecha fin', blank=True, null=True)
    pdf_autorizacion = models.FileField('PDF Autorización', upload_to='firmas/autorizaciones/%Y/',
                                        blank=True, null=True)
    firmada = models.BooleanField('Firmada', default=False)
    fecha_firma = models.DateTimeField('Fecha firma', blank=True, null=True)
    activa = models.BooleanField('Activa', default=True)

    class Meta:
        verbose_name = 'Autorización / Representación'
        verbose_name_plural = 'Autorizaciones / Representaciones'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f'{self.cliente} - {self.representante}'
