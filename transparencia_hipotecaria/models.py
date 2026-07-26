from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from notaria.models import Escritura
from agenda_notarial.models import CitaFirma
from django.conf import settings


class ActaTransparencia(AuditableMixin):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente de realizar'),
        ('REALIZADO', 'Test realizado'),
        ('APTO', 'Apto para firmar'),
        ('NO_APTO', 'No apto - requiere asesoramiento'),
        ('FIRMADO', 'Hipoteca firmada'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='actas_transparencia',
                                verbose_name='Cliente')
    escritura = models.ForeignKey(Escritura, on_delete=models.CASCADE, related_name='actas_transparencia',
                                  verbose_name='Escritura hipotecaria', blank=True, null=True)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE')
    fecha_acta = models.DateTimeField('Fecha del acta', blank=True, null=True)
    notario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, verbose_name='Notario')
    pdf_fiper = models.FileField('PDF FIPER/FEIN', upload_to='transparencia/fiper/%Y/',
                                 blank=True, null=True,
                                 help_text='Ficha de Información Precontractual')
    pdf_acta = models.FileField('PDF Acta', upload_to='transparencia/actas/%Y/',
                                blank=True, null=True)
    fecha_limite_firma = models.DateField('Fecha límite firma (10 días hábiles)',
                                          blank=True, null=True)
    cita_firma = models.ForeignKey(CitaFirma, on_delete=models.SET_NULL, null=True, blank=True,
                                   verbose_name='Cita de firma')
    respuestas_test = models.TextField('Respuestas test (JSON)', blank=True, null=True)
    resultado_test = models.TextField('Resultado test', blank=True, null=True)
    observaciones = models.TextField('Observaciones', blank=True, null=True)

    class Meta:
        verbose_name = 'Acta de Transparencia Hipotecaria'
        verbose_name_plural = 'Actas de Transparencia Hipotecaria'
        ordering = ['-created_at']

    def __str__(self):
        return f'Transparencia - {self.cliente} - {self.get_estado_display()}'
