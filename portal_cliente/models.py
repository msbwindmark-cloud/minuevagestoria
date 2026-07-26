from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from expedientes.models import Expediente
from documentos.models import Documento


class PortalClienteConfig(models.Model):
    cliente = models.OneToOneField(Cliente, on_delete=models.CASCADE, related_name='portal_config',
                                   verbose_name='Cliente')
    activo = models.BooleanField('Portal activo', default=True)
    token_acceso = models.CharField('Token de acceso', max_length=255, unique=True, blank=True, null=True)
    ultimo_acceso = models.DateTimeField('Último acceso', blank=True, null=True)
    puede_subir_documentos = models.BooleanField('Puede subir documentos', default=True)
    puede_descargar_documentos = models.BooleanField('Puede descargar documentos', default=True)
    puede_ver_expedientes = models.BooleanField('Puede ver expedientes', default=True)

    class Meta:
        verbose_name = 'Configuración Portal Cliente'
        verbose_name_plural = 'Configuraciones Portal Cliente'

    def __str__(self):
        return f'Portal - {self.cliente}'


class MensajePortal(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='mensajes_portal',
                                verbose_name='Cliente')
    asunto = models.CharField('Asunto', max_length=255)
    mensaje = models.TextField('Mensaje')
    leido = models.BooleanField('Leído', default=False)
    fecha_envio = models.DateTimeField(auto_now_add=True, verbose_name='Fecha envío')
    fecha_lectura = models.DateTimeField('Fecha lectura', blank=True, null=True)
    remitente_gestoria = models.BooleanField('Remitente gestoría', default=True)

    class Meta:
        verbose_name = 'Mensaje del Portal'
        verbose_name_plural = 'Mensajes del Portal'
        ordering = ['-fecha_envio']

    def __str__(self):
        return f'{self.asunto} - {self.cliente}'


class DocumentoSubidoCliente(AuditableMixin):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='subidas_portal',
                                verbose_name='Cliente')
    archivo = models.FileField('Archivo', upload_to='portal_cliente/%Y/%m/')
    descripcion = models.CharField('Descripción', max_length=255)
    procesado = models.BooleanField('Procesado por gestoría', default=False)
    procesado_por = models.ForeignKey('users.User', on_delete=models.SET_NULL,
                                      null=True, blank=True, verbose_name='Procesado por')
    documento_creado = models.ForeignKey(Documento, on_delete=models.SET_NULL,
                                         null=True, blank=True, verbose_name='Documento creado')
    ip_subida = models.GenericIPAddressField('IP de subida', blank=True, null=True)

    class Meta:
        verbose_name = 'Documento subido por cliente'
        verbose_name_plural = 'Documentos subidos por clientes'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.cliente} - {self.descripcion}'
