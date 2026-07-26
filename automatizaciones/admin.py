from django.contrib import admin
from .models import WebhookEndpoint, TareaRPA, LogAutomatizacion


@admin.register(WebhookEndpoint)
class WebhookEndpointAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'evento', 'url', 'activo', 'ultimo_envio']
    list_filter = ['activo', 'evento']
    search_fields = ['nombre', 'url']


@admin.register(TareaRPA)
class TareaRPAAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'estado', 'periodicidad', 'ultima_ejecucion', 'proxima_ejecucion']
    list_filter = ['estado', 'tipo']
    search_fields = ['nombre']


@admin.register(LogAutomatizacion)
class LogAutomatizacionAdmin(admin.ModelAdmin):
    list_display = ['resultado', 'tarea_rpa', 'fecha', 'mensaje']
    list_filter = ['resultado', 'fecha']
    search_fields = ['mensaje']
    date_hierarchy = 'fecha'
