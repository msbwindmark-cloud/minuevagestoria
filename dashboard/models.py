from django.db import models
from django.conf import settings


class PanelConfig(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                   related_name='dashboard_config', verbose_name='Usuario')
    widgets_activos = models.TextField('Widgets activos', blank=True, null=True,
                                       help_text='JSON con configuración de widgets')
    periodo_por_defecto = models.CharField('Periodo por defecto', max_length=20, default='MES')

    class Meta:
        verbose_name = 'Configuración de Panel'
        verbose_name_plural = 'Configuraciones de Paneles'

    def __str__(self):
        return f'Dashboard - {self.usuario}'


class Indicador(models.Model):
    TIPO_CHOICES = [
        ('CONTADOR', 'Contador'),
        ('GRAFICO', 'Gráfico'),
        ('TABLA', 'Tabla'),
        ('ALERTA', 'Alerta'),
    ]
    nombre = models.CharField('Nombre', max_length=200)
    tipo = models.CharField('Tipo', max_length=10, choices=TIPO_CHOICES)
    query_sql = models.TextField('Query SQL', blank=True, null=True)
    visible = models.BooleanField('Visible', default=True)
    orden = models.IntegerField('Orden', default=0)
    icono = models.CharField('Icono', max_length=50, default='bi-graph-up')

    class Meta:
        verbose_name = 'Indicador'
        verbose_name_plural = 'Indicadores'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class MetricasAlmacenadas(models.Model):
    nombre = models.CharField('Nombre', max_length=200)
    valor = models.DecimalField('Valor', max_digits=14, decimal_places=2)
    periodo = models.CharField('Periodo', max_length=50, help_text='Ej: 2026-T1')
    fecha_registro = models.DateTimeField(auto_now_add=True, verbose_name='Fecha registro')
    metadata = models.TextField('Metadatos (JSON)', blank=True, null=True)

    class Meta:
        verbose_name = 'Métrica Almacenada'
        verbose_name_plural = 'Métricas Almacenadas'
        ordering = ['-fecha_registro']

    def __str__(self):
        return f'{self.nombre} - {self.periodo}: {self.valor}'
