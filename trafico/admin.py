from django.contrib import admin
from .models import Vehiculo, TramiteDGT, Multa


@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ['matricula', 'marca', 'modelo', 'cliente', 'fecha_matriculacion']
    search_fields = ['matricula', 'marca', 'modelo', 'cliente__nombre_razon_social']


@admin.register(TramiteDGT)
class TramiteDGTAdmin(admin.ModelAdmin):
    list_display = ['tipo', 'vehiculo', 'cliente', 'estado', 'fecha_solicitud', 'tasa']
    list_filter = ['tipo', 'estado']
    search_fields = ['vehiculo__matricula', 'cliente__nombre_razon_social']


@admin.register(Multa)
class MultaAdmin(admin.ModelAdmin):
    list_display = ['vehiculo', 'fecha', 'organismo', 'importe', 'pagada', 'recurrida']
    list_filter = ['pagada', 'recurrida']
    search_fields = ['vehiculo__matricula', 'organismo']
