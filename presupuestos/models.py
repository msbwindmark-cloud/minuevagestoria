from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class Presupuesto(AuditableMixin):
    ESTADO_CHOICES = [
        ('BORRADOR', 'Borrador'),
        ('ENVIADO', 'Enviado al cliente'),
        ('ACEPTADO', 'Aceptado'),
        ('RECHAZADO', 'Rechazado'),
        ('CONVERTIDO', 'Convertido a expediente'),
        ('CADUCADO', 'Caducado'),
    ]
    numero = models.CharField('Número', max_length=50, unique=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='presupuestos',
                                verbose_name='Cliente')
    asunto = models.CharField('Asunto', max_length=255, help_text='Ej: Presupuesto herencia')
    descripcion = models.TextField('Descripción', blank=True, null=True)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='BORRADOR')
    base_imponible = models.DecimalField('Base imponible (€)', max_digits=10, decimal_places=2,
                                         blank=True, null=True)
    iva = models.DecimalField('IVA (%)', max_digits=5, decimal_places=2, default=21.00)
    total = models.DecimalField('Total (€)', max_digits=10, decimal_places=2, blank=True, null=True)
    pdf = models.FileField('PDF Presupuesto', upload_to='presupuestos/%Y/%m/', blank=True, null=True)
    enviado_email = models.BooleanField('Enviado por email', default=False)
    enviado_whatsapp = models.BooleanField('Enviado por WhatsApp', default=False)
    fecha_validez = models.DateField('Fecha de validez', blank=True, null=True)
    expediente_creado = models.ForeignKey('expedientes.Expediente', on_delete=models.SET_NULL,
                                          null=True, blank=True, related_name='presupuesto_origen_rel',
                                          verbose_name='Expediente creado')
    enlace_aceptacion = models.CharField('Enlace de aceptación', max_length=255, blank=True, null=True)
    fecha_aceptacion = models.DateTimeField('Fecha aceptación', blank=True, null=True)

    class Meta:
        verbose_name = 'Presupuesto'
        verbose_name_plural = 'Presupuestos'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.numero} - {self.cliente} - {self.asunto[:50]}'


class LineaPresupuesto(models.Model):
    presupuesto = models.ForeignKey(Presupuesto, on_delete=models.CASCADE, related_name='lineas',
                                    verbose_name='Presupuesto')
    descripcion = models.CharField('Descripción', max_length=255)
    cantidad = models.DecimalField('Cantidad', max_digits=10, decimal_places=2, default=1)
    precio_unitario = models.DecimalField('Precio unitario (€)', max_digits=10, decimal_places=2)
    importe = models.DecimalField('Importe (€)', max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = 'Línea de Presupuesto'
        verbose_name_plural = 'Líneas de Presupuesto'

    def __str__(self):
        return f'{self.descripcion} - {self.importe}€'


class PlantillaPresupuesto(models.Model):
    nombre = models.CharField('Nombre', max_length=200)
    descripcion = models.TextField('Descripción', blank=True, null=True)
    lineas_defecto = models.TextField('Líneas por defecto (JSON)', blank=True, null=True,
                                       help_text='Lista de líneas predefinidas')
    activo = models.BooleanField('Activo', default=True)

    class Meta:
        verbose_name = 'Plantilla de Presupuesto'
        verbose_name_plural = 'Plantillas de Presupuestos'

    def __str__(self):
        return self.nombre
