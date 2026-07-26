from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class Vehiculo(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='vehiculos',
                                verbose_name='Cliente')
    matricula = models.CharField('Matrícula', max_length=20, unique=True)
    marca = models.CharField('Marca', max_length=100)
    modelo = models.CharField('Modelo', max_length=100)
    bastidor = models.CharField('Nº Bastidor', max_length=50, blank=True, null=True)
    fecha_matriculacion = models.DateField('Fecha matriculación', blank=True, null=True)
    combustible = models.CharField('Combustible', max_length=50, blank=True, null=True)
    potencia = models.IntegerField('Potencia (CV)', blank=True, null=True)
    titulares = models.TextField('Titulares', blank=True, null=True)
    cargas = models.TextField('Cargas/Embargos', blank=True, null=True)

    class Meta:
        verbose_name = 'Vehículo'
        verbose_name_plural = 'Vehículos'
        ordering = ['matricula']

    def __str__(self):
        return f'{self.matricula} - {self.marca} {self.modelo}'


class TramiteDGT(AuditableMixin):
    TIPO_CHOICES = [
        ('TRANSFERENCIA', 'Transferencia'),
        ('ALTA', 'Alta/Matriculación'),
        ('BAJA', 'Baja'),
        ('DUPLICADO_PERMISO', 'Duplicado permiso'),
        ('TRANSFERENCIA_HERENCIA', 'Transferencia por herencia'),
        ('CAMBIO_TITULAR', 'Cambio de titularidad'),
        ('ITV', 'ITV'),
        ('OTRO', 'Otro'),
    ]
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('DOC_PRESENTADA', 'Documentación presentada'),
        ('TASA_PAGADA', 'Tasa pagada'),
        ('TRAMITANDO', 'En trámite'),
        ('COMPLETADO', 'Completado'),
        ('RECHAZADO', 'Rechazado'),
    ]
    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.CASCADE, related_name='tramites_dgt',
                                 verbose_name='Vehículo')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='tramites_dgt',
                                verbose_name='Cliente')
    tipo = models.CharField('Tipo', max_length=30, choices=TIPO_CHOICES)
    estado = models.CharField('Estado', max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    fecha_solicitud = models.DateField(auto_now_add=True, verbose_name='Fecha solicitud')
    tasa = models.DecimalField('Tasa (€)', max_digits=10, decimal_places=2, blank=True, null=True)
    pdf_justificante = models.FileField('Justificante', upload_to='trafico/justificantes/%Y/',
                                        blank=True, null=True)
    observaciones = models.TextField('Observaciones', blank=True, null=True)

    class Meta:
        verbose_name = 'Trámite DGT'
        verbose_name_plural = 'Trámites DGT'
        ordering = ['-fecha_solicitud']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.vehiculo.matricula}'


class Multa(models.Model):
    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.CASCADE, related_name='multas',
                                 verbose_name='Vehículo')
    fecha = models.DateField('Fecha multa')
    organismo = models.CharField('Organismo', max_length=200, help_text='DGT, Ayuntamiento, etc.')
    importe = models.DecimalField('Importe (€)', max_digits=10, decimal_places=2)
    descripcion = models.TextField('Descripción', blank=True, null=True)
    pagada = models.BooleanField('Pagada', default=False)
    fecha_pago = models.DateField('Fecha pago', blank=True, null=True)
    pdf_notificacion = models.FileField('PDF Notificación', upload_to='trafico/multas/%Y/',
                                        blank=True, null=True)
    recurrida = models.BooleanField('Recurrida', default=False)

    class Meta:
        verbose_name = 'Multa'
        verbose_name_plural = 'Multas'
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.vehiculo.matricula} - {self.importe}€ - {self.fecha}'
