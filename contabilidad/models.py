from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from facturacion.models import Factura


class EjercicioContable(models.Model):
    año = models.IntegerField('Año', unique=True)
    fecha_inicio = models.DateField('Fecha inicio')
    fecha_fin = models.DateField('Fecha fin')
    cerrado = models.BooleanField('Cerrado', default=False)

    class Meta:
        verbose_name = 'Ejercicio Contable'
        verbose_name_plural = 'Ejercicios Contables'
        ordering = ['-año']

    def __str__(self):
        return f'Ejercicio {self.año}'


class ExtractoBancario(AuditableMixin):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='extractos',
                                verbose_name='Cliente')
    cuenta_bancaria = models.CharField('Cuenta bancaria (IBAN)', max_length=34, blank=True, null=True)
    fecha_inicio = models.DateField('Fecha inicio')
    fecha_fin = models.DateField('Fecha fin')
    archivo = models.FileField('Archivo (Norma 43/OFX/CSV)', upload_to='contabilidad/extractos/%Y/')
    procesado = models.BooleanField('Procesado', default=False)
    num_movimientos = models.IntegerField('Nº movimientos', blank=True, null=True)
    saldo_inicial = models.DecimalField('Saldo inicial (€)', max_digits=12, decimal_places=2,
                                        blank=True, null=True)
    saldo_final = models.DecimalField('Saldo final (€)', max_digits=12, decimal_places=2,
                                      blank=True, null=True)

    class Meta:
        verbose_name = 'Extracto Bancario'
        verbose_name_plural = 'Extractos Bancarios'
        ordering = ['-fecha_fin']

    def __str__(self):
        return f'{self.cliente} - {self.fecha_inicio} a {self.fecha_fin}'


class MovimientoConciliado(AuditableMixin):
    extracto = models.ForeignKey(ExtractoBancario, on_delete=models.CASCADE,
                                 related_name='movimientos', verbose_name='Extracto')
    fecha_operacion = models.DateField('Fecha operación')
    fecha_valor = models.DateField('Fecha valor', blank=True, null=True)
    concepto = models.CharField('Concepto', max_length=500)
    importe = models.DecimalField('Importe (€)', max_digits=12, decimal_places=2)
    saldo = models.DecimalField('Saldo (€)', max_digits=12, decimal_places=2, blank=True, null=True)
    tipo = models.CharField('Tipo', max_length=10, choices=[
        ('DEBE', 'Debe'),
        ('HABER', 'Haber'),
    ])
    factura_relacionada = models.ForeignKey(Factura, on_delete=models.SET_NULL,
                                            null=True, blank=True, verbose_name='Factura relacionada')
    conciliado = models.BooleanField('Conciliado', default=False)
    fecha_conciliacion = models.DateField('Fecha conciliación', blank=True, null=True)
    referencias = models.CharField('Referencias', max_length=500, blank=True, null=True)

    class Meta:
        verbose_name = 'Movimiento Conciliado'
        verbose_name_plural = 'Movimientos Conciliados'
        ordering = ['-fecha_operacion']

    def __str__(self):
        return f'{self.fecha_operacion} - {self.concepto[:50]} - {self.importe}€'


class LibroRegistro(models.Model):
    TIPO_CHOICES = [
        ('EMITIDAS', 'Libro Registro de Facturas Emitidas'),
        ('RECIBIDAS', 'Libro Registro de Facturas Recibidas'),
        ('BIENES_INVERSION', 'Libro Registro de Bienes de Inversión'),
        ('GASTOS', 'Libro Registro de Gastos'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='libros_registro',
                                verbose_name='Cliente')
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    ejercicio = models.ForeignKey(EjercicioContable, on_delete=models.CASCADE,
                                  verbose_name='Ejercicio')
    trimestre = models.IntegerField('Trimestre', blank=True, null=True)
    fecha_generacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha generación')
    archivo_csv = models.FileField('Archivo CSV/Excel', upload_to='contabilidad/libros/%Y/',
                                   blank=True, null=True)
    formato = models.CharField('Formato', max_length=50, default='CSV AEAT',
                                help_text='Formato según diseño de registros AEAT')

    class Meta:
        verbose_name = 'Libro Registro'
        verbose_name_plural = 'Libros Registro'
        ordering = ['-fecha_generacion']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente} - T{self.trimestre}/{self.ejercicio.año}'
