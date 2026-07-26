from django.db import models
from common.models import AuditableMixin
from django.conf import settings


class WebhookEndpoint(AuditableMixin):
    nombre = models.CharField('Nombre', max_length=200)
    url = models.URLField('URL del webhook')
    evento = models.CharField('Evento', max_length=100, help_text='Ej: expediente.finalizado, factura.pagada')
    secreto = models.CharField('Secreto compartido', max_length=255, blank=True, null=True)
    activo = models.BooleanField('Activo', default=True)
    ultimo_envio = models.DateTimeField('Último envío', blank=True, null=True)
    ultimo_error = models.TextField('Último error', blank=True, null=True)

    class Meta:
        verbose_name = 'Webhook Endpoint'
        verbose_name_plural = 'Webhooks Endpoints'
        ordering = ['nombre']

    def __str__(self):
        return f'{self.nombre} - {self.evento}'


class TareaRPA(AuditableMixin):
    ESTADO_CHOICES = [
        ('BORRADOR', 'Borrador'),
        ('ACTIVA', 'Activa'),
        ('EJECUTANDO', 'Ejecutando'),
        ('ERROR', 'Error'),
        ('PAUSADA', 'Pausada'),
    ]
    TIPO_CHOICES = [
        ('DESCARGAR_AEAT', 'Descargar de AEAT'),
        ('DESCARGAR_SS', 'Descargar Seguridad Social'),
        ('ENVIAR_MODELO', 'Enviar modelo fiscal'),
        ('CONSULTAR_VIDA_LABORAL', 'Consultar vida laboral'),
        ('CONSULTAR_IBI', 'Consultar IBI/Catastro'),
        ('OTRO', 'Otro'),
    ]

    nombre = models.CharField('Nombre', max_length=200)
    tipo = models.CharField('Tipo', max_length=30, choices=TIPO_CHOICES)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='BORRADOR')
    configuracion = models.TextField('Configuración (JSON)', blank=True, null=True,
                                     help_text='Parámetros del bot: URL, certificado, etc.')
    periodicidad = models.CharField('Periodicidad', max_length=50, blank=True, null=True,
                                    help_text='Ej: diaria, semanal, cada 3 horas')
    ultima_ejecucion = models.DateTimeField('Última ejecución', blank=True, null=True)
    proxima_ejecucion = models.DateTimeField('Próxima ejecución', blank=True, null=True)
    cliente_asociado = models.ForeignKey('clientes.Cliente', on_delete=models.SET_NULL,
                                         null=True, blank=True, verbose_name='Cliente asociado')
    certificado_usado = models.ForeignKey('clientes.CertificadoDigital', on_delete=models.SET_NULL,
                                          null=True, blank=True, verbose_name='Certificado usado')

    class Meta:
        verbose_name = 'Tarea RPA'
        verbose_name_plural = 'Tareas RPA'
        ordering = ['nombre']

    def __str__(self):
        return f'{self.nombre} - {self.get_tipo_display()}'


class LogAutomatizacion(models.Model):
    RESULTADO_CHOICES = [
        ('EXITO', 'Éxito'),
        ('ERROR', 'Error'),
        ('AVISO', 'Aviso'),
    ]

    tarea_rpa = models.ForeignKey(TareaRPA, on_delete=models.CASCADE, related_name='logs',
                                  verbose_name='Tarea RPA', blank=True, null=True)
    webhook = models.ForeignKey(WebhookEndpoint, on_delete=models.CASCADE, related_name='logs',
                                verbose_name='Webhook', blank=True, null=True)
    resultado = models.CharField('Resultado', max_length=10, choices=RESULTADO_CHOICES)
    mensaje = models.TextField('Mensaje')
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')
    duracion_segundos = models.IntegerField('Duración (segundos)', blank=True, null=True)
    archivo_resultado = models.FileField('Archivo resultado', upload_to='automatizaciones/logs/%Y/',
                                         blank=True, null=True)

    class Meta:
        verbose_name = 'Log de Automatización'
        verbose_name_plural = 'Logs de Automatizaciones'
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.get_resultado_display()} - {self.fecha.strftime("%d/%m/%Y %H:%M")}'
