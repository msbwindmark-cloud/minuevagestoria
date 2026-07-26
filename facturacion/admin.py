from django.contrib import admin
from .models import Factura, LineaFactura, Impuesto, CobroRecurrente, RemesaSEPA, PagoEnLinea, ExportacionContable
from common.admin_actions import (
    descargar_pdf, generar_pdf_y_guardar, enviar_por_email,
    enviar_por_whatsapp, marcar_como_enviado_hacienda,
)


class LineaFacturaInline(admin.TabularInline):
    model = LineaFactura
    extra = 1


@admin.register(Factura)
class FacturaAdmin(admin.ModelAdmin):
    list_display = ['numero', 'cliente', 'tipo', 'fecha_emision', 'base_imponible', 'total', 'estado', 'enviada_hacienda']
    list_filter = ['tipo', 'estado', 'enviada_hacienda', 'fecha_emision']
    search_fields = ['numero', 'cliente__nombre_razon_social', 'cliente__nif_cif']
    inlines = [LineaFacturaInline]
    date_hierarchy = 'fecha_emision'
    actions = [descargar_pdf, generar_pdf_y_guardar, enviar_por_email, enviar_por_whatsapp, marcar_como_enviado_hacienda]
    fieldsets = (
        ('Datos principales', {'fields': ('numero', 'cliente', 'tipo', 'estado')}),
        ('Fechas', {'fields': ('fecha_emision', 'fecha_vencimiento', 'pagada_fecha')}),
        ('Importes', {'fields': ('base_imponible', 'iva', 'irpf', 'total')}),
        ('Pago', {'fields': ('metodo_pago',)}),
        ('Envíos', {'fields': ('enviada_email', 'enviada_whatsapp')}),
        ('Veri*Factu / TicketBAI', {'fields': ('hash_verificacion', 'qr_ticketbai', 'enviada_hacienda', 'fecha_envio_hacienda')}),
        ('Archivos', {'fields': ('pdf', 'notas')}),
    )


@admin.register(LineaFactura)
class LineaFacturaAdmin(admin.ModelAdmin):
    list_display = ['factura', 'descripcion', 'cantidad', 'precio_unitario', 'importe']
    search_fields = ['descripcion', 'factura__numero']


@admin.register(Impuesto)
class ImpuestoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'porcentaje', 'activo']
    list_filter = ['tipo', 'activo']
    list_editable = ['activo']


@admin.register(CobroRecurrente)
class CobroRecurrenteAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'concepto', 'importe', 'periodo', 'proximo_cobro', 'activo']
    list_filter = ['activo', 'periodo']
    search_fields = ['cliente__nombre_razon_social', 'concepto']
    date_hierarchy = 'proximo_cobro'


@admin.register(RemesaSEPA)
class RemesaSEPAAdmin(admin.ModelAdmin):
    list_display = ['periodo', 'estado', 'total_importe', 'num_ordenes', 'fecha_generacion']
    list_filter = ['estado']


@admin.register(PagoEnLinea)
class PagoEnLineaAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'importe', 'estado', 'metodo_pago', 'fecha_pago']
    list_filter = ['estado', 'metodo_pago']
    search_fields = ['cliente__nombre_razon_social']


@admin.register(ExportacionContable)
class ExportacionContableAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'software', 'periodo', 'fecha_exportacion', 'num_asientos']
    list_filter = ['software']
    search_fields = ['cliente__nombre_razon_social']
