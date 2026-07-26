from django.contrib import admin
from .models import ActaTransparencia


@admin.register(ActaTransparencia)
class ActaTransparenciaAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'escritura', 'estado', 'fecha_acta', 'notario', 'fecha_limite_firma']
    list_filter = ['estado']
    search_fields = ['cliente__nombre_razon_social']
