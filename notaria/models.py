from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class Protocolo(AuditableMixin):
    numero = models.IntegerField('Número de protocolo')
    año = models.IntegerField('Año')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='protocolos',
                                verbose_name='Cliente')
    notario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, related_name='protocolos_notario',
                                verbose_name='Notario')
    fecha = models.DateField('Fecha')
    tipo_acto = models.CharField('Tipo de acto', max_length=200)
    cuantia = models.DecimalField('Cuantía (€)', max_digits=14, decimal_places=2,
                                  blank=True, null=True)
    observaciones = models.TextField('Observaciones', blank=True, null=True)

    class Meta:
        verbose_name = 'Protocolo'
        verbose_name_plural = 'Protocolos'
        unique_together = ['numero', 'año']
        ordering = ['-año', '-numero']

    def __str__(self):
        return f'Protocolo Nº {self.numero}/{self.año}'


class Escritura(AuditableMixin):
    ESTADO_CHOICES = [
        ('BORRADOR', 'Borrador'),
        ('REVISADO', 'Revisado por Oficial'),
        ('LISTO_FIRMA', 'Listo para Lectura/Firma'),
        ('FIRMADO', 'Firmado'),
        ('COPIA_AUTORIZADA', 'Pendiente de Copia Autorizada'),
        ('LIQUIDADA', 'Liquidada'),
        ('REGISTRADA', 'Registrada'),
    ]

    protocolo = models.ForeignKey(Protocolo, on_delete=models.CASCADE, related_name='escrituras',
                                  verbose_name='Protocolo')
    matriz = models.FileField('Matriz (PDF)', upload_to='escrituras/matrices/%Y/', blank=True, null=True)
    estado = models.CharField('Estado', max_length=20, choices=ESTADO_CHOICES, default='BORRADOR')
    contenido = models.TextField('Contenido/Borrador', blank=True, null=True)
    fecha_firma = models.DateTimeField('Fecha de firma', blank=True, null=True)
    num_folios = models.IntegerField('Nº de folios', blank=True, null=True,
                                     help_text='Para cálculo de arancel')

    class Meta:
        verbose_name = 'Escritura'
        verbose_name_plural = 'Escrituras'

    def __str__(self):
        return f'Escritura - {self.protocolo}'


class Otorgante(AuditableMixin):
    escritura = models.ForeignKey(Escritura, on_delete=models.CASCADE, related_name='otorgantes',
                                  verbose_name='Escritura')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='otorgantes',
                                verbose_name='Cliente')
    tipo_compareciente = models.CharField('Tipo', max_length=100, blank=True, null=True)
    representacion = models.TextField('Representación', blank=True, null=True)
    verificado = models.BooleanField('DNI/NIE verificado', default=False)
    estado_civil = models.CharField('Estado civil', max_length=50, blank=True, null=True)

    class Meta:
        verbose_name = 'Otorgante'
        verbose_name_plural = 'Otorgantes'

    def __str__(self):
        return f'{self.cliente} - {self.escritura}'


class MedioPago(models.Model):
    TIPO_CHOICES = [
        ('EFECTIVO', 'Efectivo'),
        ('TRANSFERENCIA', 'Transferencia'),
        ('CHEQUE', 'Cheque'),
        ('TARJETA', 'Tarjeta'),
        ('OTRO', 'Otro'),
    ]
    escritura = models.ForeignKey(Escritura, on_delete=models.CASCADE, related_name='medios_pago',
                                  verbose_name='Escritura')
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    importe = models.DecimalField('Importe (€)', max_digits=12, decimal_places=2)
    entidad = models.CharField('Entidad bancaria', max_length=200, blank=True, null=True)
    numero_operacion = models.CharField('Nº Operación', max_length=100, blank=True, null=True)
    verificado_lpbc = models.BooleanField('Verificado LPBC', default=False,
                                          help_text='Prevención blanqueo capitales')

    class Meta:
        verbose_name = 'Medio de Pago'
        verbose_name_plural = 'Medios de Pago'

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.importe}€'


class Copia(models.Model):
    TIPO_CHOICES = [
        ('AUTORIZADA', 'Copia Autorizada'),
        ('SIMPLE', 'Copia Simple'),
    ]
    escritura = models.ForeignKey(Escritura, on_delete=models.CASCADE, related_name='copias',
                                  verbose_name='Escritura')
    tipo = models.CharField('Tipo', max_length=15, choices=TIPO_CHOICES)
    destinatario = models.CharField('Destinatario', max_length=255)
    fecha_expedicion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha expedición')
    pdf = models.FileField('PDF', upload_to='escrituras/copias/%Y/', blank=True, null=True)
    asentada_protocolo = models.BooleanField('Asentada en protocolo', default=False)

    class Meta:
        verbose_name = 'Copia'
        verbose_name_plural = 'Copias'
        ordering = ['-fecha_expedicion']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.escritura}'


class LibroIndicador(models.Model):
    numero = models.IntegerField('Número')
    año = models.IntegerField('Año')
    TIPO_CHOICES = [
        ('LEGITIMACION', 'Legitimación de firma'),
        ('TESTIMONIO', 'Testimonio por exhibición'),
        ('OTRO', 'Otro'),
    ]
    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, verbose_name='Cliente')
    notario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, verbose_name='Notario')
    fecha = models.DateField(auto_now_add=True, verbose_name='Fecha')
    descripcion = models.TextField('Descripción')
    arancel = models.DecimalField('Arancel (€)', max_digits=10, decimal_places=2,
                                  blank=True, null=True)
    pdf_diligencia = models.FileField('PDF Diligencia', upload_to='notaria/libro_indicador/%Y/',
                                      blank=True, null=True)

    class Meta:
        verbose_name = 'Libro Indicador'
        verbose_name_plural = 'Libros Indicadores'
        unique_together = ['numero', 'año']
        ordering = ['-año', '-numero']

    def __str__(self):
        return f'LI Nº {self.numero}/{self.año} - {self.get_tipo_display()}'


class Poliza(models.Model):
    SECCION_CHOICES = [
        ('A', 'Sección A - Créditos'),
        ('B', 'Sección B - Préstamos'),
        ('C', 'Sección C - Descuento'),
        ('D', 'Sección D - Avales'),
    ]
    seccion = models.CharField('Sección', max_length=5, choices=SECCION_CHOICES)
    numero_asiento = models.IntegerField('Nº de asiento')
    año = models.IntegerField('Año')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, verbose_name='Cliente')
    entidad_bancaria = models.CharField('Entidad bancaria', max_length=200)
    importe = models.DecimalField('Importe (€)', max_digits=14, decimal_places=2)
    fecha_intervencion = models.DateField('Fecha intervención')
    notario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, verbose_name='Notario')
    pdf_poliza = models.FileField('PDF Póliza', upload_to='notaria/polizas/%Y/',
                                  blank=True, null=True)
    apoderados_validados = models.BooleanField('Apoderados validados', default=False)

    class Meta:
        verbose_name = 'Póliza Mercantil'
        verbose_name_plural = 'Pólizas Mercantiles'
        unique_together = ['seccion', 'numero_asiento', 'año']
        ordering = ['-año', 'seccion', 'numero_asiento']

    def __str__(self):
        return f'Póliza {self.seccion}-{self.numero_asiento}/{self.año}'


class ArancelCalculo(models.Model):
    escritura = models.ForeignKey(Escritura, on_delete=models.CASCADE, related_name='aranceles',
                                  verbose_name='Escritura', blank=True, null=True)
    tipo_documento = models.CharField('Tipo documento', max_length=200)
    cuantia = models.DecimalField('Cuantía (€)', max_digits=14, decimal_places=2)
    num_folios = models.IntegerField('Nº folios', default=1)
    num_copias_autorizadas = models.IntegerField('Copias autorizadas', default=1)
    num_copias_simples = models.IntegerField('Copias simples', default=0)
    honorarios = models.DecimalField('Honorarios (€)', max_digits=10, decimal_places=2,
                                     blank=True, null=True)
    suplidos = models.DecimalField('Suplidos (€)', max_digits=10, decimal_places=2,
                                   blank=True, null=True)
    iva = models.DecimalField('IVA (€)', max_digits=10, decimal_places=2, blank=True, null=True)
    total = models.DecimalField('Total (€)', max_digits=10, decimal_places=2, blank=True, null=True)
    fecha_calculo = models.DateTimeField(auto_now_add=True, verbose_name='Fecha cálculo')
    pdf_factura = models.FileField('Factura PDF', upload_to='notaria/aranceles/%Y/',
                                   blank=True, null=True)

    class Meta:
        verbose_name = 'Cálculo de Arancel'
        verbose_name_plural = 'Cálculos de Aranceles'
        ordering = ['-fecha_calculo']

    def __str__(self):
        return f'Arancel {self.tipo_documento} - {self.cuantia}€'


class ExpedienteJurisdiccion(AuditableMixin):
    TIPO_CHOICES = [
        ('HEREDEROS', 'Declaración de Herederos Abintestato'),
        ('MATRIMONIO', 'Matrimonio ante Notario'),
        ('DIVORCIO', 'Divorcio ante Notario'),
        ('MONITORIO', 'Reclamación Monitorio Notarial'),
        ('OTRO', 'Otro'),
    ]
    ESTADO_CHOICES = [
        ('INICIADO', 'Iniciado'),
        ('DOCUMENTACION', 'Recabando documentación'),
        ('VISTO', 'Visto'),
        ('RESUELTO', 'Resuelto'),
        ('ARCHIVADO', 'Archivado'),
    ]

    tipo = models.CharField('Tipo', max_length=20, choices=TIPO_CHOICES)
    numero_expediente = models.CharField('Nº Expediente', max_length=50, unique=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, verbose_name='Cliente',
                                related_name='expedientes_jurisdiccion')
    notario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                null=True, blank=True, verbose_name='Notario')
    estado = models.CharField('Estado', max_length=20, choices=ESTADO_CHOICES, default='INICIADO')
    fecha_inicio = models.DateField(auto_now_add=True, verbose_name='Fecha inicio')
    fecha_resolucion = models.DateField('Fecha resolución', blank=True, null=True)
    observaciones = models.TextField('Observaciones', blank=True, null=True)
    pdf_resolucion = models.FileField('PDF Resolución', upload_to='notaria/jurisdiccion/%Y/',
                                      blank=True, null=True)

    class Meta:
        verbose_name = 'Expediente de Jurisdicción Voluntaria'
        verbose_name_plural = 'Expedientes de Jurisdicción Voluntaria'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f'{self.get_tipo_display()} - {self.numero_expediente}'
