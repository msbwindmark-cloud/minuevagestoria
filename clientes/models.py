from django.db import models
from common.models import AuditableMixin
from django.conf import settings


class Cliente(AuditableMixin):
    TIPO_CHOICES = [
        ('PARTICULAR', 'Particular'),
        ('AUTONOMO', 'Autónomo'),
        ('PYME', 'Pyme'),
    ]

    nombre_razon_social = models.CharField('Nombre/Razón Social', max_length=255)
    nif_cif = models.CharField('NIF/CIF', max_length=20, unique=True)
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES, default='PARTICULAR')
    email = models.EmailField('Email', blank=True, null=True)
    telefono = models.CharField('Teléfono', max_length=20, blank=True, null=True)
    direccion = models.TextField('Dirección fiscal', blank=True, null=True)
    iban = models.CharField('IBAN', max_length=34, blank=True, null=True)
    notas = models.TextField('Notas', blank=True, null=True)
    is_active = models.BooleanField('Activo', default=True)
    tags = models.CharField('Etiquetas', max_length=500, blank=True, null=True, help_text='Separar por comas')
    claves_acceso = models.TextField('Claves de acceso (cifrado)', blank=True, null=True,
                                     help_text='Claves AEAT, SS, etc. cifradas')
    email_dedicado = models.CharField('Email dedicado', max_length=255, blank=True, null=True,
                                      help_text='Email único para recepción de facturas')
    acepto_rgpd = models.BooleanField('Acepta RGPD', default=False)
    fecha_aceptacion_rgpd = models.DateTimeField('Fecha aceptación RGPD', blank=True, null=True)
    notificar_whatsapp = models.BooleanField('Notificar por WhatsApp', default=False)
    notificar_email = models.BooleanField('Notificar por Email', default=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['nombre_razon_social']

    def __str__(self):
        return f'{self.nombre_razon_social} ({self.nif_cif})'


class CertificadoDigital(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='certificados',
                                verbose_name='Cliente')
    archivo = models.FileField('Archivo .p12/.pfx', upload_to='certificados/%Y/')
    password = models.CharField('Contraseña', max_length=500, help_text='Cifrada')
    fecha_expiracion = models.DateField('Fecha de expiración')
    fecha_caducidad_aviso = models.DateField('Fecha aviso caducidad', blank=True, null=True)
    emitido_por = models.CharField('Emitido por', max_length=200, blank=True, null=True)
    serie = models.CharField('Nº Serie', max_length=200, blank=True, null=True)
    activo = models.BooleanField('Activo', default=True)
    avisado_30d = models.BooleanField('Avisado 30 días antes', default=False)
    avisado_7d = models.BooleanField('Avisado 7 días antes', default=False)

    class Meta:
        verbose_name = 'Certificado Digital'
        verbose_name_plural = 'Certificados Digitales'
        ordering = ['-fecha_expiracion']

    def __str__(self):
        return f'{self.cliente} - Exp: {self.fecha_expiracion}'


class NotaRapida(models.Model):
    TIPO_CHOICES = [
        ('LLAMADA', 'Llamada telefónica'),
        ('VISITA', 'Visita presencial'),
        ('EMAIL', 'Email'),
        ('WHATSAPP', 'WhatsApp'),
        ('OTRO', 'Otro'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='notas_rapidas',
                                verbose_name='Cliente')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, verbose_name='Usuario')
    tipo = models.CharField('Tipo', max_length=15, choices=TIPO_CHOICES, default='LLAMADA')
    contenido = models.TextField('Contenido')
    etiqueta_companero = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                           null=True, blank=True, related_name='notas_etiquetadas',
                                           verbose_name='Etiquetar a')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')
    tarea_pendiente = models.BooleanField('Tarea pendiente', default=False)

    class Meta:
        verbose_name = 'Nota Rápida / Bitácora'
        verbose_name_plural = 'Notas Rápidas / Bitácora'
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente} - {self.fecha.strftime("%d/%m/%Y %H:%M")}'


class Organizacion(models.Model):
    nombre = models.CharField('Nombre', max_length=255)
    slug = models.SlugField(unique=True)
    logo = models.ImageField('Logo', upload_to='organizaciones/logos/', blank=True, null=True)
    dominio = models.CharField('Dominio personalizado', max_length=255, blank=True, null=True)
    colores = models.CharField('Colores personalizados (JSON)', max_length=500, blank=True, null=True)
    activo = models.BooleanField('Activo', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Organización'
        verbose_name_plural = 'Organizaciones'

    def __str__(self):
        return self.nombre
