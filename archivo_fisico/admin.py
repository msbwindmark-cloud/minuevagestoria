from django.contrib import admin
from .models import UbicacionArchivo, DocumentoFisico, PrestamoDocumento


class PrestamoInline(admin.TabularInline):
    model = PrestamoDocumento
    extra = 0
    readonly_fields = ['usuario', 'fecha_prestamo']


@admin.register(UbicacionArchivo)
class UbicacionArchivoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo']
    list_filter = ['activo']


@admin.register(DocumentoFisico)
class DocumentoFisicoAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'tipo', 'descripcion', 'ubicacion', 'prestado', 'devuelto']
    list_filter = ['tipo', 'prestado', 'devuelto']
    search_fields = ['cliente__nombre_razon_social', 'descripcion']
    inlines = [PrestamoInline]


@admin.register(PrestamoDocumento)
class PrestamoDocumentoAdmin(admin.ModelAdmin):
    list_display = ['documento', 'usuario', 'fecha_prestamo', 'devuelto']
    list_filter = ['devuelto']
    search_fields = ['documento__descripcion', 'usuario__email']
