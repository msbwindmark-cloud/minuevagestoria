from django.contrib import admin
from .models import Trabajador, Nomina, ContratoLaboral, BajaMedica, ParteAccidente


class NominaInline(admin.TabularInline):
    model = Nomina
    extra = 0


class ContratoInline(admin.TabularInline):
    model = ContratoLaboral
    extra = 0


@admin.register(Trabajador)
class TrabajadorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'nif', 'cliente_empresa', 'categoria', 'fecha_alta']
    list_filter = ['categoria']
    search_fields = ['nombre', 'nif', 'cliente_empresa__nombre_razon_social']
    inlines = [NominaInline, ContratoInline]


@admin.register(Nomina)
class NominaAdmin(admin.ModelAdmin):
    list_display = ['trabajador', 'periodo', 'fecha', 'bruto', 'neto', 'enviado_trabajador']
    list_filter = ['periodo', 'enviado_trabajador']
    search_fields = ['trabajador__nombre']


@admin.register(ContratoLaboral)
class ContratoLaboralAdmin(admin.ModelAdmin):
    list_display = ['trabajador', 'tipo', 'fecha_inicio', 'fecha_fin', 'salario_base', 'activo']
    list_filter = ['tipo', 'activo']
    search_fields = ['trabajador__nombre']


@admin.register(BajaMedica)
class BajaMedicaAdmin(admin.ModelAdmin):
    list_display = ['trabajador', 'fecha_inicio', 'fecha_fin_prevista', 'tipo', 'activa', 'comunicado_ss']
    list_filter = ['activa', 'comunicado_ss', 'tipo']
    search_fields = ['trabajador__nombre']


@admin.register(ParteAccidente)
class ParteAccidenteAdmin(admin.ModelAdmin):
    list_display = ['trabajador', 'fecha_accidente', 'tipo', 'mutua', 'comunicado_delta']
    list_filter = ['comunicado_delta', 'tipo']
    search_fields = ['trabajador__nombre']
