from django.contrib import admin
from .models import Cliente, CertificadoDigital, NotaRapida


class CertificadoDigitalInline(admin.TabularInline):
    model = CertificadoDigital
    extra = 0


class NotaRapidaInline(admin.TabularInline):
    model = NotaRapida
    extra = 0
    readonly_fields = ['usuario', 'fecha']


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre_razon_social', 'nif_cif', 'tipo', 'email', 'telefono', 'is_active']
    list_filter = ['tipo', 'is_active', 'acepto_rgpd']
    search_fields = ['nombre_razon_social', 'nif_cif', 'email', 'tags']
    list_editable = ['is_active']
    date_hierarchy = 'created_at'
    inlines = [CertificadoDigitalInline, NotaRapidaInline]
    fieldsets = (
        ('Datos principales', {'fields': ('nombre_razon_social', 'nif_cif', 'tipo', 'is_active')}),
        ('Contacto', {'fields': ('email', 'telefono', 'direccion', 'email_dedicado')}),
        ('Datos fiscales', {'fields': ('iban', 'claves_acceso')}),
        ('Clasificación', {'fields': ('tags',)}),
        ('Notificaciones', {'fields': ('notificar_whatsapp', 'notificar_email')}),
        ('RGPD', {'fields': ('acepto_rgpd', 'fecha_aceptacion_rgpd')}),
        ('Notas', {'fields': ('notas',)}),
    )


@admin.register(CertificadoDigital)
class CertificadoDigitalAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'emitido_por', 'fecha_expiracion', 'activo', 'avisado_30d', 'avisado_7d']
    list_filter = ['activo', 'avisado_30d', 'avisado_7d']
    search_fields = ['cliente__nombre_razon_social', 'serie']
    date_hierarchy = 'fecha_expiracion'


@admin.register(NotaRapida)
class NotaRapidaAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'usuario', 'tipo', 'tarea_pendiente', 'fecha']
    list_filter = ['tipo', 'tarea_pendiente', 'fecha']
    search_fields = ['cliente__nombre_razon_social', 'contenido']
    date_hierarchy = 'fecha'
