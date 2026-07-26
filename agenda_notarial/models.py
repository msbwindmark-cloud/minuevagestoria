from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from notaria.models import Escritura
from django.conf import settings


class SalaFirma(models.Model):
    nombre = models.CharField('Nombre', max_length=100, help_text='Ej: Sala 1, Sala Principal')
    capacidad = models.IntegerField('Capacidad', default=10)
    activa = models.BooleanField('Activa', default=True)

    class Meta:
        verbose_name = 'Sala de Firma'
        verbose_name_plural = 'Salas de Firma'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class CitaFirma(AuditableMixin):
    ESTADO_CHOICES = [
        ('PROGRAMADA', 'Programada'),
        ('LECTURA', 'En lectura'),
        ('FIRMADA', 'Firmada'),
        ('CANCELADA', 'Cancelada'),
        ('REPROGRAMADA', 'Reprogramada'),
    ]
    escritura = models.ForeignKey(Escritura, on_delete=models.CASCADE, related_name='citas_firma',
                                  verbose_name='Escritura', blank=True, null=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='citas_notariales',
                                verbose_name='Cliente')
    notario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, related_name='citas_notario',
                                verbose_name='Notario')
    sala = models.ForeignKey(SalaFirma, on_delete=models.SET_NULL, null=True, blank=True,
                             verbose_name='Sala')
    fecha_hora = models.DateTimeField('Fecha y hora')
    duracion_minutos = models.IntegerField('Duración (min)', default=30)
    estado = models.CharField('Estado', max_length=20, choices=ESTADO_CHOICES, default='PROGRAMADA')
    notas_internas = models.TextField('Notas internas', blank=True, null=True)
    confirmada = models.BooleanField('Confirmada', default=False)
    fecha_confirmacion = models.DateTimeField('Fecha confirmación', blank=True, null=True)
    otorgantes = models.ManyToManyField(Cliente, related_name='citas_como_otorgante',
                                        blank=True, verbose_name='Otorgantes adicionales')

    class Meta:
        verbose_name = 'Cita de Firma Notarial'
        verbose_name_plural = 'Citas de Firmas Notariales'
        ordering = ['fecha_hora']

    def __str__(self):
        return f'{self.cliente} - {self.fecha_hora.strftime("%d/%m/%Y %H:%M")} - {self.get_estado_display()}'
