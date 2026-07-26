from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente


class Factura(AuditableMixin):
    TIPO_CHOICES = [
        ('EMITIDA', 'Emitida'),
        ('RECIBIDA', 'Recibida'),
    ]
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADA', 'Pagada'),
        ('VENCIDA', 'Vencida'),
        ('CANCELADA', 'Cancelada'),
        ('RECURRING', 'Recurrente'),
    ]
    METODO_PAGO_CHOICES = [
        ('TRANSFERENCIA', 'Transferencia'),
        ('TARJETA', 'Tarjeta'),
        ('BIZUM', 'Bizum'),
        ('SEPA', 'SEPA'),
        ('EFECTIVO', 'Efectivo'),
        ('OTRO', 'Otro'),
    ]

    numero = models.CharField('Número de factura', max_length=50, unique=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='facturas',
                                verbose_name='Cliente')
    tipo = models.CharField('Tipo', max_length=10, choices=TIPO_CHOICES)
    fecha_emision = models.DateField('Fecha de emisión')
    fecha_vencimiento = models.DateField('Fecha de vencimiento', blank=True, null=True)
    base_imponible = models.DecimalField('Base imponible (€)', max_digits=12, decimal_places=2)
    iva = models.DecimalField('IVA (%)', max_digits=5, decimal_places=2, default=21.00)
    irpf = models.DecimalField('IRPF (%)', max_digits=5, decimal_places=2, default=0.00)
    total = models.DecimalField('Total (€)', max_digits=12, decimal_places=2)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE')
    pdf = models.FileField('PDF', upload_to='facturas/%Y/%m/', blank=True, null=True)
    notas = models.TextField('Notas', blank=True, null=True)
    metodo_pago = models.CharField('Método de pago', max_length=20,
                                   choices=METODO_PAGO_CHOICES, blank=True, null=True)
    pagada_fecha = models.DateField('Fecha de pago', blank=True, null=True)
    enviada_email = models.BooleanField('Enviada por email', default=False)
    enviada_whatsapp = models.BooleanField('Enviada por WhatsApp', default=False)
    hash_verificacion = models.CharField('Hash de verificación', max_length=128,
                                         blank=True, null=True,
                                         help_text='Para TicketBAI / Veri*Factu')
    qr_ticketbai = models.TextField('QR TicketBAI', blank=True, null=True)
    enviada_hacienda = models.BooleanField('Enviada a Hacienda', default=False,
                                           help_text='Veri*Factu / TicketBAI')
    fecha_envio_hacienda = models.DateTimeField('Fecha envío Hacienda', blank=True, null=True)

    class Meta:
        verbose_name = 'Factura'
        verbose_name_plural = 'Facturas'
        ordering = ['-fecha_emision']

    def __str__(self):
        return f'{self.numero} - {self.cliente} - {self.total}€'


class LineaFactura(models.Model):
    factura = models.ForeignKey(Factura, on_delete=models.CASCADE, related_name='lineas',
                                verbose_name='Factura')
    descripcion = models.CharField('Descripción', max_length=255)
    cantidad = models.DecimalField('Cantidad', max_digits=10, decimal_places=2, default=1)
    precio_unitario = models.DecimalField('Precio unitario (€)', max_digits=10, decimal_places=2)
    importe = models.DecimalField('Importe (€)', max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = 'Línea de Factura'
        verbose_name_plural = 'Líneas de Factura'

    def __str__(self):
        return f'{self.descripcion} - {self.importe}€'


class Impuesto(models.Model):
    nombre = models.CharField('Nombre', max_length=100)
    tipo = models.CharField('Tipo', max_length=20, choices=[
        ('IVA', 'IVA'),
        ('IRPF', 'IRPF'),
        ('SOCIEDADES', 'Impuesto de Sociedades'),
    ])
    porcentaje = models.DecimalField('Porcentaje', max_digits=5, decimal_places=2)
    activo = models.BooleanField('Activo', default=True)

    class Meta:
        verbose_name = 'Impuesto'
        verbose_name_plural = 'Impuestos'

    def __str__(self):
        return f'{self.nombre} ({self.porcentaje}%)'


class CobroRecurrente(AuditableMixin):
    PERIODO_CHOICES = [
        ('MENSUAL', 'Mensual'),
        ('TRIMESTRAL', 'Trimestral'),
        ('SEMESTRAL', 'Semestral'),
        ('ANUAL', 'Anual'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='cobros_recurrentes',
                                verbose_name='Cliente')
    concepto = models.CharField('Concepto', max_length=255)
    importe = models.DecimalField('Importe (€)', max_digits=10, decimal_places=2)
    periodo = models.CharField('Periodo', max_length=15, choices=PERIODO_CHOICES, default='MENSUAL')
    dia_cobro = models.IntegerField('Día de cobro', default=1)
    proximo_cobro = models.DateField('Próximo cobro')
    activo = models.BooleanField('Activo', default=True)
    fecha_fin = models.DateField('Fecha fin', blank=True, null=True)
    mandato_sepa = models.FileField('Mandato SEPA PDF', upload_to='sepa/mandatos/%Y/',
                                    blank=True, null=True)

    class Meta:
        verbose_name = 'Cobro Recurrente'
        verbose_name_plural = 'Cobros Recurrentes'
        ordering = ['proximo_cobro']

    def __str__(self):
        return f'{self.cliente} - {self.concepto} - {self.importe}€ ({self.get_periodo_display()})'


class RemesaSEPA(AuditableMixin):
    ESTADO_CHOICES = [
        ('BORRADOR', 'Borrador'),
        ('GENERADA', 'Generada'),
        ('ENVIADA', 'Enviada al banco'),
        ('COBRADA', 'Cobrada'),
        ('RECHAZADA', 'Rechazada'),
    ]
    fecha_generacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha generación')
    periodo = models.CharField('Periodo', max_length=100, help_text='Ej: Julio 2026')
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='BORRADOR')
    archivo_xml = models.FileField('Archivo XML SEPA', upload_to='sepa/remesas/%Y/',
                                   blank=True, null=True)
    total_importe = models.DecimalField('Total (€)', max_digits=12, decimal_places=2,
                                        blank=True, null=True)
    num_ordenes = models.IntegerField('Nº de órdenes', blank=True, null=True)
    cobros = models.ManyToManyField(CobroRecurrente, blank=True, verbose_name='Cobros incluidos')

    class Meta:
        verbose_name = 'Remesa SEPA'
        verbose_name_plural = 'Remesas SEPA'
        ordering = ['-fecha_generacion']

    def __str__(self):
        return f'Remesa {self.periodo} - {self.get_estado_display()}'


class PagoEnLinea(AuditableMixin):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente de pago'),
        ('PAGADO', 'Pagado'),
        ('CANCELADO', 'Cancelado'),
        ('EXPIRADO', 'Expirado'),
    ]
    factura = models.ForeignKey(Factura, on_delete=models.CASCADE, related_name='pagos_en_linea',
                                verbose_name='Factura', blank=True, null=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='pagos_en_linea',
                                verbose_name='Cliente')
    importe = models.DecimalField('Importe (€)', max_digits=10, decimal_places=2)
    estado = models.CharField('Estado', max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE')
    enlace_unico = models.CharField('Enlace único', max_length=255, unique=True)
    metodo_pago = models.CharField('Método', max_length=20, blank=True, null=True)
    fecha_pago = models.DateTimeField('Fecha pago', blank=True, null=True)
    id_transaccion = models.CharField('ID Transacción', max_length=200, blank=True, null=True)
    enviado_whatsapp = models.BooleanField('Enviado por WhatsApp', default=False)
    enviado_email = models.BooleanField('Enviado por email', default=False)
    fecha_expiracion = models.DateTimeField('Fecha expiración', blank=True, null=True)

    class Meta:
        verbose_name = 'Pago en Línea'
        verbose_name_plural = 'Pagos en Línea'
        ordering = ['-created_at']

    def __str__(self):
        return f'Pago {self.importe}€ - {self.get_estado_display()}'


class ExportacionContable(AuditableMixin):
    SOFTWARE_CHOICES = [
        ('A3', 'A3 Software'),
        ('SAGE', 'Sage'),
        ('CONTAPLUS', 'Contaplus'),
        ('CSV', 'CSV genérico'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='exportaciones', verbose_name='Cliente')
    software = models.CharField('Software destino', max_length=15, choices=SOFTWARE_CHOICES)
    periodo = models.CharField('Periodo', max_length=100, help_text='Ej: T1 2026')
    fecha_exportacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha exportación')
    archivo = models.FileField('Archivo exportado', upload_to='exportaciones/%Y/', blank=True, null=True)
    num_asientos = models.IntegerField('Nº asientos', blank=True, null=True)
    formato = models.CharField('Formato', max_length=50, help_text='CSV, TXT, etc.')
    class Meta:
        verbose_name = 'Exportación Contable'
        verbose_name_plural = 'Exportaciones Contables'
        ordering = ['-fecha_exportacion']
    def __str__(self):
        return f'{self.get_software_display()} - {self.cliente} - {self.periodo}'
