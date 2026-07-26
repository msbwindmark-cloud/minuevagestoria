from django.contrib import admin
from .models import PortalClienteConfig, MensajePortal, DocumentoSubidoCliente


@admin.register(PortalClienteConfig)
class PortalClienteConfigAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'activo', 'ultimo_acceso']
    list_filter = ['activo']
    search_fields = ['cliente__nombre_razon_social']


@admin.register(MensajePortal)
class MensajePortalAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'asunto', 'leido', 'remitente_gestoria', 'fecha_envio']
    list_filter = ['leido', 'remitente_gestoria']
    search_fields = ['cliente__nombre_razon_social', 'asunto', 'mensaje']


@admin.register(DocumentoSubidoCliente)
class DocumentoSubidoClienteAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'descripcion', 'procesado', 'procesado_por', 'created_at']
    list_filter = ['procesado']
    search_fields = ['cliente__nombre_razon_social', 'descripcion']
