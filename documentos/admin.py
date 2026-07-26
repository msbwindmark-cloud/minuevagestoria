from django.contrib import admin
from .models import Documento


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'expediente', 'tipo', 'visible_cliente', 'fecha_subida']
    list_filter = ['tipo', 'visible_cliente', 'fecha_subida']
    search_fields = ['cliente__nombre_razon_social', 'cliente__nif_cif', 'descripcion']
    date_hierarchy = 'fecha_subida'
