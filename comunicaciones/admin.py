from django.contrib import admin
from .models import PlantillaComunicacion, HistorialComunicacion, CampaniaComunicacion


@admin.register(PlantillaComunicacion)
class PlantillaComunicacionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'canal', 'activo']
    list_filter = ['canal', 'activo']
    search_fields = ['nombre']


@admin.register(HistorialComunicacion)
class HistorialComunicacionAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'canal', 'asunto', 'estado', 'fecha_envio', 'destinatario']
    list_filter = ['canal', 'estado', 'fecha_envio']
    search_fields = ['cliente__nombre_razon_social', 'asunto', 'mensaje']
    date_hierarchy = 'fecha_envio'


@admin.register(CampaniaComunicacion)
class CampaniaComunicacionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'plantilla', 'canal', 'estado', 'fecha_programada', 'enviados', 'exitosos']
    list_filter = ['estado', 'canal']
    search_fields = ['nombre']
