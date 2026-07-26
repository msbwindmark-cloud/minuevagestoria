from django.contrib import admin
from .models import Presupuesto, LineaPresupuesto, PlantillaPresupuesto


class LineaPresupuestoInline(admin.TabularInline):
    model = LineaPresupuesto
    extra = 1


@admin.register(Presupuesto)
class PresupuestoAdmin(admin.ModelAdmin):
    list_display = ['numero', 'cliente', 'asunto', 'estado', 'base_imponible', 'total', 'fecha_validez']
    list_filter = ['estado']
    search_fields = ['numero', 'cliente__nombre_razon_social', 'asunto']
    inlines = [LineaPresupuestoInline]


@admin.register(LineaPresupuesto)
class LineaPresupuestoAdmin(admin.ModelAdmin):
    list_display = ['presupuesto', 'descripcion', 'cantidad', 'precio_unitario', 'importe']
    search_fields = ['descripcion']


@admin.register(PlantillaPresupuesto)
class PlantillaPresupuestoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo']
    list_filter = ['activo']
