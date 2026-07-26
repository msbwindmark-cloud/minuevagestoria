from django.contrib import admin
from .models import Expediente, HistorialExpediente, PlantillaChecklist, ChecklistTarea, TimeEntry, VistaGuardada, ValidadorModelo, Sustitucion


class HistorialExpedienteInline(admin.TabularInline):
    model = HistorialExpediente
    extra = 0
    readonly_fields = ['usuario', 'estado_anterior', 'estado_nuevo', 'nota', 'fecha']
    can_delete = False


class TimeEntryInline(admin.TabularInline):
    model = TimeEntry
    extra = 0
    readonly_fields = ['usuario', 'fecha_inicio', 'duracion_minutos']


@admin.register(Expediente)
class ExpedienteAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'cliente', 'tipo_tramite', 'estado', 'asignado_a', 'fecha_limite', 'presupuesto']
    list_filter = ['estado', 'tipo_tramite', 'presupuesto_aceptado']
    search_fields = ['codigo', 'cliente__nombre_razon_social', 'cliente__nif_cif']
    inlines = [HistorialExpedienteInline, TimeEntryInline]
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Identificación', {'fields': ('codigo', 'cliente', 'tipo_tramite')}),
        ('Estado', {'fields': ('estado', 'asignado_a', 'fecha_limite')}),
        ('Detalles', {'fields': ('descripcion',)}),
        ('Presupuesto', {'fields': ('presupuesto', 'presupuesto_aceptado', 'presupuesto_origen')}),
    )


@admin.register(HistorialExpediente)
class HistorialExpedienteAdmin(admin.ModelAdmin):
    list_display = ['expediente', 'usuario', 'estado_anterior', 'estado_nuevo', 'fecha']
    list_filter = ['fecha']
    search_fields = ['expediente__codigo', 'nota']
    readonly_fields = ['expediente', 'usuario', 'estado_anterior', 'estado_nuevo', 'nota', 'fecha']


@admin.register(PlantillaChecklist)
class PlantillaChecklistAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo']
    list_filter = ['activo']


@admin.register(ChecklistTarea)
class ChecklistTareaAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'periodo', 'tarea', 'completado', 'fecha_completado']
    list_filter = ['completado', 'periodo']
    search_fields = ['cliente__nombre_razon_social', 'tarea']


@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'descripcion', 'cliente', 'expediente', 'duracion_minutos', 'facturable']
    list_filter = ['facturable', 'fecha_inicio']
    search_fields = ['descripcion', 'cliente__nombre_razon_social']
    date_hierarchy = 'fecha_inicio'


@admin.register(VistaGuardada)
class VistaGuardadaAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'nombre', 'modelo', 'visible', 'orden']
    list_filter = ['visible', 'modelo']
    search_fields = ['nombre', 'usuario__email']


@admin.register(ValidadorModelo)
class ValidadorModeloAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'modelo', 'periodo', 'valido', 'errores', 'advertencias', 'fecha_validacion']
    list_filter = ['valido', 'modelo']
    search_fields = ['cliente__nombre_razon_social']


@admin.register(Sustitucion)
class SustitucionAdmin(admin.ModelAdmin):
    list_display = ['gestor_origen', 'gestor_destino', 'fecha_inicio', 'fecha_fin', 'activa']
    list_filter = ['activa']
    search_fields = ['gestor_origen__email', 'gestor_destino__email']
    date_hierarchy = 'fecha_inicio'
