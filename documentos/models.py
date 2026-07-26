from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from expedientes.models import Expediente


class Documento(AuditableMixin):
    TIPO_CHOICES = [
        ('DNI', 'DNI/NIF'),
        ('ESCRITURA', 'Escritura'),
        ('CONTRATO', 'Contrato'),
        ('MODELO303', 'Modelo 303'),
        ('MODELO130', 'Modelo 130'),
        ('MODELO390', 'Modelo 390'),
        ('NOMINA', 'Nómina'),
        ('FACTURA', 'Factura'),
        ('OTRO', 'Otro'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='documentos',
                                verbose_name='Cliente')
    expediente = models.ForeignKey(Expediente, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='documentos', verbose_name='Expediente')
    archivo = models.FileField('Archivo', upload_to='documentos/%Y/%m/')
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES, default='OTRO')
    descripcion = models.TextField('Descripción', blank=True, null=True)
    visible_cliente = models.BooleanField('Visible para el cliente', default=False)
    fecha_subida = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de subida')

    class Meta:
        verbose_name = 'Documento'
        verbose_name_plural = 'Documentos'
        ordering = ['-fecha_subida']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.cliente}'
