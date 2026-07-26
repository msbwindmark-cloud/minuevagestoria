from django.contrib import admin
from .models import EjercicioContable, ExtractoBancario, MovimientoConciliado, LibroRegistro


class MovimientoInline(admin.TabularInline):
    model = MovimientoConciliado
    extra = 0
    readonly_fields = ['fecha_operacion', 'concepto', 'importe', 'tipo']


@admin.register(EjercicioContable)
class EjercicioContableAdmin(admin.ModelAdmin):
    list_display = ['año', 'fecha_inicio', 'fecha_fin', 'cerrado']
    list_filter = ['cerrado']


@admin.register(ExtractoBancario)
class ExtractoBancarioAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'cuenta_bancaria', 'fecha_inicio', 'fecha_fin', 'procesado', 'num_movimientos']
    list_filter = ['procesado']
    search_fields = ['cliente__nombre_razon_social', 'cuenta_bancaria']
    inlines = [MovimientoInline]


@admin.register(MovimientoConciliado)
class MovimientoConciliadoAdmin(admin.ModelAdmin):
    list_display = ['fecha_operacion', 'concepto', 'importe', 'tipo', 'conciliado', 'factura_relacionada']
    list_filter = ['conciliado', 'tipo']
    search_fields = ['concepto', 'referencias']
    date_hierarchy = 'fecha_operacion'


@admin.register(LibroRegistro)
class LibroRegistroAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'tipo', 'ejercicio', 'trimestre', 'fecha_generacion']
    list_filter = ['tipo', 'ejercicio']
    search_fields = ['cliente__nombre_razon_social']
