from django.contrib import admin
from .models import EnvioCertificado


@admin.register(EnvioCertificado)
class EnvioCertificadoAdmin(admin.ModelAdmin):
    list_display = ['tipo', 'destinatario_nombre', 'asunto', 'estado', 'fecha_envio', 'coste']
    list_filter = ['tipo', 'estado']
    search_fields = ['destinatario_nombre', 'asunto', 'codigo_seguimiento']
