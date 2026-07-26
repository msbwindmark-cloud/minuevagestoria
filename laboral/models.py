from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class Trabajador(models.Model):
    cliente_empresa = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='trabajadores',
                                        verbose_name='Cliente (empresa)')
    nombre = models.CharField('Nombre', max_length=255)
    nif = models.CharField('NIF', max_length=20)
    numero_afiliacion = models.CharField('Nº Afiliación SS', max_length=50, blank=True, null=True)
    fecha_alta = models.DateField('Fecha de alta', blank=True, null=True)
    categoria = models.CharField('Categoría', max_length=100, blank=True, null=True)
    grupo_cotizacion = models.CharField('Grupo cotización', max_length=10, blank=True, null=True)
    email = models.EmailField('Email', blank=True, null=True)
    telefono = models.CharField('Teléfono', max_length=20, blank=True, null=True)

    class Meta:
        verbose_name = 'Trabajador'
        verbose_name_plural = 'Trabajadores'
        unique_together = ['cliente_empresa', 'nif']

    def __str__(self):
        return f'{self.nombre} - {self.cliente_empresa}'


class Nomina(AuditableMixin):
    trabajador = models.ForeignKey(Trabajador, on_delete=models.CASCADE, related_name='nominas',
                                   verbose_name='Trabajador')
    periodo = models.CharField('Periodo', max_length=50, help_text='Ej: Enero 2026')
    fecha = models.DateField('Fecha nómina')
    bruto = models.DecimalField('Bruto (€)', max_digits=10, decimal_places=2)
    deducciones = models.DecimalField('Deducciones (€)', max_digits=10, decimal_places=2)
    neto = models.DecimalField('Neto (€)', max_digits=10, decimal_places=2)
    pdf = models.FileField('PDF Nómina', upload_to='laboral/nominas/%Y/%m/', blank=True, null=True)
    enviado_trabajador = models.BooleanField('Enviado al trabajador', default=False)
    fecha_envio = models.DateTimeField('Fecha envío', blank=True, null=True)

    class Meta:
        verbose_name = 'Nómina'
        verbose_name_plural = 'Nóminas'
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.trabajador} - {self.periodo}'


class ContratoLaboral(AuditableMixin):
    TIPO_CHOICES = [
        ('INDEFINIDO', 'Indefinido'),
        ('TEMPORAL', 'Temporal'),
        ('FORMACION', 'Formación'),
        ('PARCIAL', 'Jornada parcial'),
        ('OTRO', 'Otro'),
    ]
    trabajador = models.ForeignKey(Trabajador, on_delete=models.CASCADE, related_name='contratos',
                                   verbose_name='Trabajador')
    tipo = models.CharField('Tipo', max_length=15, choices=TIPO_CHOICES)
    fecha_inicio = models.DateField('Fecha inicio')
    fecha_fin = models.DateField('Fecha fin', blank=True, null=True)
    salario_base = models.DecimalField('Salario base (€)', max_digits=10, decimal_places=2)
    pdf_contrato = models.FileField('PDF Contrato', upload_to='laboral/contratos/%Y/',
                                    blank=True, null=True)
    activo = models.BooleanField('Activo', default=True)
    fecha_baja = models.DateField('Fecha de baja', blank=True, null=True)
    motivo_baja = models.TextField('Motivo baja', blank=True, null=True)

    class Meta:
        verbose_name = 'Contrato Laboral'
        verbose_name_plural = 'Contratos Laborales'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f'{self.trabajador} - {self.get_tipo_display()}'


class BajaMedica(AuditableMixin):
    trabajador = models.ForeignKey(Trabajador, on_delete=models.CASCADE, related_name='bajas',
                                   verbose_name='Trabajador')
    fecha_inicio = models.DateField('Fecha inicio baja')
    fecha_fin_prevista = models.DateField('Fecha fin prevista', blank=True, null=True)
    fecha_fin_real = models.DateField('Fecha fin real', blank=True, null=True)
    tipo = models.CharField('Tipo', max_length=50, help_text='Ej: IT, Maternidad, Paternidad')
    diagnostico = models.TextField('Diagnóstico', blank=True, null=True)
    pdf_parte = models.FileField('PDF Parte médico', upload_to='laboral/bajas/%Y/',
                                 blank=True, null=True)
    comunicado_ss = models.BooleanField('Comunicado a SS', default=False)
    fecha_comunicacion = models.DateField('Fecha comunicación SS', blank=True, null=True)
    activa = models.BooleanField('Activa', default=True)

    class Meta:
        verbose_name = 'Baja Médica'
        verbose_name_plural = 'Bajas Médicas'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f'{self.trabajador} - {self.fecha_inicio}'


class ParteAccidente(AuditableMixin):
    trabajador = models.ForeignKey(Trabajador, on_delete=models.CASCADE, related_name='accidentes',
                                   verbose_name='Trabajador')
    fecha_accidente = models.DateField('Fecha del accidente')
    tipo = models.CharField('Tipo', max_length=100, help_text='Ej: In itinere, Laboral')
    descripcion = models.TextField('Descripción')
    mutua = models.CharField('Mutua', max_length=200, blank=True, null=True)
    pdf_parte = models.FileField('PDF Parte', upload_to='laboral/accidentes/%Y/',
                                 blank=True, null=True)
    comunicado_delta = models.BooleanField('Comunicado Delta', default=False)
    fecha_comunicacion = models.DateField('Fecha comunicación', blank=True, null=True)
    num_expediente = models.CharField('Nº expediente mutua', max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = 'Parte de Accidente'
        verbose_name_plural = 'Partes de Accidentes'
        ordering = ['-fecha_accidente']

    def __str__(self):
        return f'{self.trabajador} - {self.fecha_accidente}'
