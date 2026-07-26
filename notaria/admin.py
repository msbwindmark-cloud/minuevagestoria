from django.contrib import admin
from .models import (Protocolo, Escritura, Otorgante, MedioPago, Copia,
                     LibroIndicador, Poliza, ArancelCalculo, ExpedienteJurisdiccion)


class OtorganteInline(admin.TabularInline):
    model = Otorgante
    extra = 1


class MedioPagoInline(admin.TabularInline):
    model = MedioPago
    extra = 1


class CopiaInline(admin.TabularInline):
    model = Copia
    extra = 1


@admin.register(Protocolo)
class ProtocoloAdmin(admin.ModelAdmin):
    list_display = ['numero', 'año', 'cliente', 'notario', 'fecha', 'tipo_acto', 'cuantia']
    list_filter = ['año', 'fecha']
    search_fields = ['cliente__nombre_razon_social', 'tipo_acto']
    date_hierarchy = 'fecha'


@admin.register(Escritura)
class EscrituraAdmin(admin.ModelAdmin):
    list_display = ['protocolo', 'estado', 'num_folios', 'fecha_firma']
    list_filter = ['estado']
    search_fields = ['protocolo__numero', 'protocolo__cliente__nombre_razon_social']
    inlines = [OtorganteInline, MedioPagoInline, CopiaInline]


@admin.register(Otorgante)
class OtorganteAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'escritura', 'tipo_compareciente', 'verificado']
    list_filter = ['verificado']
    search_fields = ['cliente__nombre_razon_social']


@admin.register(MedioPago)
class MedioPagoAdmin(admin.ModelAdmin):
    list_display = ['escritura', 'tipo', 'importe', 'entidad', 'verificado_lpbc']
    list_filter = ['tipo', 'verificado_lpbc']
    search_fields = ['entidad', 'numero_operacion']


@admin.register(Copia)
class CopiaAdmin(admin.ModelAdmin):
    list_display = ['escritura', 'tipo', 'destinatario', 'fecha_expedicion', 'asentada_protocolo']
    list_filter = ['tipo', 'asentada_protocolo']


@admin.register(LibroIndicador)
class LibroIndicadorAdmin(admin.ModelAdmin):
    list_display = ['numero', 'año', 'tipo', 'cliente', 'notario', 'fecha', 'arancel']
    list_filter = ['año', 'tipo']
    search_fields = ['cliente__nombre_razon_social', 'descripcion']


@admin.register(Poliza)
class PolizaAdmin(admin.ModelAdmin):
    list_display = ['seccion', 'numero_asiento', 'año', 'cliente', 'entidad_bancaria', 'importe']
    list_filter = ['seccion', 'año']
    search_fields = ['cliente__nombre_razon_social', 'entidad_bancaria']


@admin.register(ArancelCalculo)
class ArancelCalculoAdmin(admin.ModelAdmin):
    list_display = ['tipo_documento', 'cuantia', 'honorarios', 'suplidos', 'iva', 'total', 'fecha_calculo']
    list_filter = ['fecha_calculo']
    search_fields = ['tipo_documento']


@admin.register(ExpedienteJurisdiccion)
class ExpedienteJurisdiccionAdmin(admin.ModelAdmin):
    list_display = ['tipo', 'numero_expediente', 'cliente', 'notario', 'estado', 'fecha_inicio']
    list_filter = ['tipo', 'estado']
    search_fields = ['numero_expediente', 'cliente__nombre_razon_social']
