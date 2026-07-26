from django.contrib import admin
from .models import SalaFirma, CitaFirma


@admin.register(SalaFirma)
class SalaFirmaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'capacidad', 'activa']
    list_filter = ['activa']


@admin.register(CitaFirma)
class CitaFirmaAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'notario', 'sala', 'fecha_hora', 'estado', 'confirmada']
    list_filter = ['estado', 'confirmada']
    search_fields = ['cliente__nombre_razon_social', 'notario__email']
    date_hierarchy = 'fecha_hora'
    filter_horizontal = ['otorgantes']
