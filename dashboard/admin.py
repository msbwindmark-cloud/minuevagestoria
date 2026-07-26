from django.contrib import admin
from .models import PanelConfig, Indicador, MetricasAlmacenadas


@admin.register(PanelConfig)
class PanelConfigAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'periodo_por_defecto']
    search_fields = ['usuario__email']


@admin.register(Indicador)
class IndicadorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'visible', 'orden']
    list_filter = ['tipo', 'visible']


@admin.register(MetricasAlmacenadas)
class MetricasAlmacenadasAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'valor', 'periodo', 'fecha_registro']
    list_filter = ['periodo']
    search_fields = ['nombre']
