from django.db import models
from common.models import AuditableMixin
from clientes.models import Cliente
from django.conf import settings


class Expediente(AuditableMixin):
    ESTADO_CHOICES = [
        ('PENDIENTE_DOC', 'Pendiente de Documentación'),
        ('DOC_RECIBIDA', 'Documentación Recibida'),
        ('EN_PROCESO', 'En Proceso'),
        ('PRESENTADO', 'Presentado en Organismo'),
        ('FINALIZADO', 'Finalizado'),
        ('CANCELADO', 'Cancelado'),
    ]
    TRAMITE_CHOICES = [
        ('ALTA_AUTONOMO', 'Alta Autónomo'),
        ('TRANSFERENCIA_VEHICULO', 'Transferencia Vehículo'),
        ('RENTA', 'Renta'),
        ('IVA', 'IVA'),
        ('SOCIAL', 'Seguridad Social'),
        ('LABORAL', 'Laboral'),
        ('HERENCIA', 'Herencia'),
        ('COMPRAVENTA', 'Compraventa'),
        ('OTRO', 'Otro'),
    ]
    codigo = models.CharField('Código', max_length=50, unique=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='expedientes', verbose_name='Cliente')
    tipo_tramite = models.CharField('Tipo de Trámite', max_length=50, choices=TRAMITE_CHOICES)
    estado = models.CharField('Estado', max_length=30, choices=ESTADO_CHOICES, default='PENDIENTE_DOC')
    asignado_a = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='expedientes_asignados', verbose_name='Asignado a')
    fecha_limite = models.DateField('Fecha límite', blank=True, null=True)
    descripcion = models.TextField('Descripción', blank=True, null=True)
    presupuesto = models.DecimalField('Presupuesto (€)', max_digits=10, decimal_places=2, blank=True, null=True)
    presupuesto_aceptado = models.BooleanField('Presupuesto aceptado', default=False)
    presupuesto_origen = models.ForeignKey('presupuestos.Presupuesto', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Presupuesto origen')

    class Meta:
        verbose_name = 'Expediente'
        verbose_name_plural = 'Expedientes'
        ordering = ['-created_at']
    def __str__(self):
        return f'{self.codigo} - {self.cliente} - {self.get_estado_display()}'


class HistorialExpediente(models.Model):
    expediente = models.ForeignKey(Expediente, on_delete=models.CASCADE, related_name='historial', verbose_name='Expediente')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Usuario')
    estado_anterior = models.CharField('Estado anterior', max_length=30, blank=True, null=True)
    estado_nuevo = models.CharField('Estado nuevo', max_length=30, blank=True, null=True)
    nota = models.TextField('Nota', blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')
    class Meta:
        verbose_name = 'Historial de Expediente'
        verbose_name_plural = 'Historiales de Expedientes'
        ordering = ['-fecha']
    def __str__(self):
        return f'{self.expediente.codigo} - {self.fecha.strftime("%d/%m/%Y %H:%M")}'


class PlantillaChecklist(models.Model):
    nombre = models.CharField('Nombre', max_length=200, help_text='Ej: Cierre 1er Trimestre')
    descripcion = models.TextField('Descripción', blank=True, null=True)
    tareas = models.TextField('Tareas (una por línea)', help_text='Ej: Facturas emitidas revisadas\nFacturas recibidas subidas\nCuadrado de IVA\nModelo 303 presentado\nPDF enviado al cliente')
    activo = models.BooleanField('Activo', default=True)
    class Meta:
        verbose_name = 'Plantilla de Checklist'
        verbose_name_plural = 'Plantillas de Checklists'
    def __str__(self):
        return self.nombre


class ChecklistTarea(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='checklists', verbose_name='Cliente')
    plantilla = models.ForeignKey(PlantillaChecklist, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Plantilla')
    periodo = models.CharField('Periodo', max_length=100, help_text='Ej: T1 2026, T2 2026')
    tarea = models.CharField('Tarea', max_length=500)
    completado = models.BooleanField('Completado', default=False)
    completado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Completado por')
    fecha_completado = models.DateTimeField('Fecha completado', blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha creación')
    orden = models.IntegerField('Orden', default=0)
    class Meta:
        verbose_name = 'Tarea de Checklist'
        verbose_name_plural = 'Tareas de Checklists'
        ordering = ['cliente', 'periodo', 'orden']
    def __str__(self):
        return f'{self.cliente} - {self.tarea[:50]}'


class TimeEntry(models.Model):
    expediente = models.ForeignKey(Expediente, on_delete=models.CASCADE, related_name='time_entries', blank=True, null=True, verbose_name='Expediente')
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='time_entries', blank=True, null=True, verbose_name='Cliente')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='Usuario')
    descripcion = models.CharField('Descripción', max_length=255)
    fecha_inicio = models.DateTimeField('Fecha inicio')
    fecha_fin = models.DateTimeField('Fecha fin', blank=True, null=True)
    duracion_minutos = models.IntegerField('Duración (minutos)', blank=True, null=True)
    facturable = models.BooleanField('Facturable', default=True)
    tarifa_hora = models.DecimalField('Tarifa hora (€)', max_digits=8, decimal_places=2, blank=True, null=True)
    class Meta:
        verbose_name = 'Registro de Tiempo'
        verbose_name_plural = 'Registros de Tiempo'
        ordering = ['-fecha_inicio']
    def __str__(self):
        return f'{self.usuario} - {self.descripcion[:50]} - {self.duracion_minutos or 0}min'


class VistaGuardada(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vistas_guardadas', verbose_name='Usuario')
    nombre = models.CharField('Nombre', max_length=200, help_text='Ej: Mi Renta del Día')
    modelo = models.CharField('Modelo', max_length=50, default='expedientes.Expediente')
    filtros = models.TextField('Filtros (JSON)', help_text='Configuración de filtros en formato JSON')
    orden = models.IntegerField('Orden', default=0)
    visible = models.BooleanField('Visible', default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha creación')
    class Meta:
        verbose_name = 'Vista Guardada'
        verbose_name_plural = 'Vistas Guardadas'
        ordering = ['usuario', 'orden']
    def __str__(self):
        return f'{self.usuario} - {self.nombre}'


class ValidadorModelo(models.Model):
    MODELO_CHOICES = [
        ('303', 'Modelo 303 - IVA'), ('130', 'Modelo 130 - IRPF'), ('390', 'Modelo 390 - Resumen IVA'),
        ('111', 'Modelo 111 - IRPF'), ('115', 'Modelo 115 - Alquileres'), ('347', 'Modelo 347 - Operaciones'),
    ]
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='validaciones', verbose_name='Cliente')
    modelo = models.CharField('Modelo', max_length=10, choices=MODELO_CHOICES)
    periodo = models.CharField('Periodo', max_length=100, help_text='Ej: 1T 2026')
    fecha_validacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha validación')
    resultado = models.TextField('Resultado', help_text='JSON con errores y advertencias')
    errores = models.IntegerField('Errores', default=0)
    advertencias = models.IntegerField('Advertencias', default=0)
    valido = models.BooleanField('Válido', default=False)
    class Meta:
        verbose_name = 'Validador de Modelo'
        verbose_name_plural = 'Validadores de Modelos'
        ordering = ['-fecha_validacion']
    def __str__(self):
        return f'{self.get_modelo_display()} - {self.cliente} - {self.periodo}'


class Sustitucion(models.Model):
    gestor_origen = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                      related_name='sustituciones_origen', verbose_name='Gestor sustituido')
    gestor_destino = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                       related_name='sustituciones_destino', verbose_name='Gestor sustituto')
    fecha_inicio = models.DateField('Fecha inicio')
    fecha_fin = models.DateField('Fecha fin')
    motivo = models.CharField('Motivo', max_length=200, blank=True, null=True)
    activa = models.BooleanField('Activa', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Sustitución'
        verbose_name_plural = 'Sustituciones'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f'{self.gestor_origen} → {self.gestor_destino} ({self.fecha_inicio} - {self.fecha_fin})'

    def aplicar(self):
        count = Expediente.objects.filter(asignado_a=self.gestor_origen,
            estado__in=['PENDIENTE_DOC', 'DOC_RECIBIDA', 'EN_PROCESO']).update(asignado_a=self.gestor_destino)
        return count

    def revertir(self):
        self.activa = False
        self.save()
