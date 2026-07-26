from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente


class Vencimiento(AuditableMixin):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('PRESENTADO', 'Presentado'),
        ('PAGADO', 'Pagado'),
        ('VENCIDO', 'Vencido'),
        ('EN_CURSO', 'En curso'),
    ]

    nombre = models.CharField('Nombre', max_length=200, help_text='Ej: Modelo 130 - 1º Trimestre')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='vencimientos',
                                verbose_name='Cliente')
    fecha_limite = models.DateField('Fecha límite')
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE')
    importe = models.DecimalField('Importe (€)', max_digits=12, decimal_places=2,
                                  blank=True, null=True)
    notas = models.TextField('Notas', blank=True, null=True)
    modelo_oficial = models.CharField('Modelo oficial', max_length=50, blank=True, null=True,
                                      help_text='Ej: 303, 130, 390, 111')

    class Meta:
        verbose_name = 'Vencimiento'
        verbose_name_plural = 'Vencimientos'
        ordering = ['fecha_limite']

    def __str__(self):
        return f'{self.nombre} - {self.cliente} - {self.fecha_limite}'


class AlertaFiscal(AuditableMixin):
    TIPO_CHOICES = [
        ('VENCIMIENTO', 'Vencimiento próximo'),
        ('SIN_ACTIVIDAD', 'Sin actividad registrada'),
        ('DESVIACION', 'Desviación interanual'),
        ('RIESGO', 'Riesgo fiscal detectado'),
        ('CERTIFICADO', 'Certificado próximo a caducar'),
        ('REQUERIMIENTO', 'Requerimiento AEAT'),
    ]
    SEVERIDAD_CHOICES = [
        ('BAJA', 'Baja'),
        ('MEDIA', 'Media'),
        ('ALTA', 'Alta'),
        ('CRITICA', 'Crítica'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='alertas',
                                verbose_name='Cliente')
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    severidad = models.CharField('Severidad', max_length=10, choices=SEVERIDAD_CHOICES,
                                 default='MEDIA')
    mensaje = models.TextField('Mensaje')
    leida = models.BooleanField('Leída', default=False)
    resuelta = models.BooleanField('Resuelta', default=False)
    fecha_alerta = models.DateTimeField(auto_now_add=True, verbose_name='Fecha alerta')
    fecha_limite_resolucion = models.DateTimeField('Fecha límite resolución', blank=True, null=True)
    vencimiento_relacionado = models.ForeignKey(Vencimiento, on_delete=models.SET_NULL,
                                                null=True, blank=True,
                                                verbose_name='Vencimiento relacionado')

    class Meta:
        verbose_name = 'Alerta Fiscal'
        verbose_name_plural = 'Alertas Fiscales'
        ordering = ['-fecha_alerta']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente} - {self.get_severidad_display()}'
