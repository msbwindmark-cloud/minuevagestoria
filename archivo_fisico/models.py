from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class UbicacionArchivo(models.Model):
    nombre = models.CharField('Nombre', max_length=200, help_text='Ej: Estantería A3, Caja 42')
    descripcion = models.TextField('Descripción', blank=True, null=True)
    activo = models.BooleanField('Activo', default=True)

    class Meta:
        verbose_name = 'Ubicación de Archivo'
        verbose_name_plural = 'Ubicaciones de Archivo'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class DocumentoFisico(AuditableMixin):
    TIPO_CHOICES = [
        ('ESCRITURA', 'Escritura original'),
        ('CONTRATO', 'Contrato original'),
        ('FACTURA', 'Factura física'),
        ('LIBRO', 'Libro contable'),
        ('DNI', 'DNI/Copia'),
        ('OTRO', 'Otro'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='documentos_fisicos',
                                verbose_name='Cliente')
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    descripcion = models.TextField('Descripción')
    ubicacion = models.ForeignKey(UbicacionArchivo, on_delete=models.SET_NULL, null=True,
                                  blank=True, verbose_name='Ubicación')
    fecha_entrada = models.DateTimeField(auto_now_add=True, verbose_name='Fecha entrada')
    prestado = models.BooleanField('Prestado', default=False)
    prestado_a = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, blank=True, related_name='documentos_prestados',
                                   verbose_name='Prestado a')
    fecha_prestamo = models.DateTimeField('Fecha préstamo', blank=True, null=True)
    fecha_devolucion = models.DateTimeField('Fecha devolución', blank=True, null=True)
    devuelto = models.BooleanField('Devuelto', default=True)
    observaciones = models.TextField('Observaciones', blank=True, null=True)

    class Meta:
        verbose_name = 'Documento Físico'
        verbose_name_plural = 'Documentos Físicos'
        ordering = ['-fecha_entrada']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente} - {self.descripcion[:50]}'


class PrestamoDocumento(models.Model):
    documento = models.ForeignKey(DocumentoFisico, on_delete=models.CASCADE, related_name='prestamos',
                                  verbose_name='Documento')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                verbose_name='Usuario')
    fecha_prestamo = models.DateTimeField(auto_now_add=True, verbose_name='Fecha préstamo')
    fecha_devolucion = models.DateTimeField('Fecha devolución', blank=True, null=True)
    motivo = models.CharField('Motivo', max_length=255, blank=True, null=True)
    devuelto = models.BooleanField('Devuelto', default=False)
    recibido_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name='devoluciones_recibidas',
                                     verbose_name='Recibido por')

    class Meta:
        verbose_name = 'Préstamo de Documento'
        verbose_name_plural = 'Préstamos de Documentos'
        ordering = ['-fecha_prestamo']

    def __str__(self):
        return f'{self.documento} - {self.usuario}'
