from django.contrib import admin
from .models import SolicitudFirma, DocumentoFirmado, AutorizacionRepresentacion


@admin.register(SolicitudFirma)
class SolicitudFirmaAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'documento', 'metodo', 'estado', 'fecha_envio', 'fecha_firma']
    list_filter = ['metodo', 'estado']
    search_fields = ['cliente__nombre_razon_social']


@admin.register(DocumentoFirmado)
class DocumentoFirmadoAdmin(admin.ModelAdmin):
    list_display = ['solicitud', 'fecha_firma']
    search_fields = ['solicitud__cliente__nombre_razon_social']


@admin.register(AutorizacionRepresentacion)
class AutorizacionRepresentacionAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'representante', 'gestoria', 'fecha_inicio', 'firmada', 'activa']
    list_filter = ['firmada', 'activa']
    search_fields = ['cliente__nombre_razon_social', 'representante']
