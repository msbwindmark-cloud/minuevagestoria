from django.contrib import admin
from .models import Vencimiento, AlertaFiscal


@admin.register(Vencimiento)
class VencimientoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'cliente', 'fecha_limite', 'estado', 'importe']
    list_filter = ['estado', 'fecha_limite']
    search_fields = ['nombre', 'cliente__nombre_razon_social', 'cliente__nif_cif']
    date_hierarchy = 'fecha_limite'


@admin.register(AlertaFiscal)
class AlertaFiscalAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'tipo', 'severidad', 'leida', 'resuelta', 'fecha_alerta']
    list_filter = ['tipo', 'severidad', 'leida', 'resuelta']
    search_fields = ['cliente__nombre_razon_social', 'mensaje']
    date_hierarchy = 'fecha_alerta'
