from django.contrib import admin
from .models import Consentimiento, HojaEncargo, SolicitudEjercicioDerecho


@admin.register(Consentimiento)
class ConsentimientoAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'tipo', 'estado', 'fecha_firma', 'metodo_firma']
    list_filter = ['tipo', 'estado']
    search_fields = ['cliente__nombre_razon_social']


@admin.register(HojaEncargo)
class HojaEncargoAdmin(admin.ModelAdmin):
    list_display = ['numero', 'cliente', 'estado', 'fecha_firma', 'vigente']
    list_filter = ['estado', 'vigente']
    search_fields = ['numero', 'cliente__nombre_razon_social']


@admin.register(SolicitudEjercicioDerecho)
class SolicitudEjercicioDerechoAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'tipo', 'estado', 'created_at', 'fecha_resolucion']
    list_filter = ['tipo', 'estado']
    search_fields = ['cliente__nombre_razon_social']
