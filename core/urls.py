from django.urls import path
from . import views, kanban_views, buscador_views, calculadora_views
from . import cliente_views, calendario_views, mailing_views
from . import expediente_views, factura_views, documento_views
from . import notaria_views, laboral_views, trafico_views
from . import export_views, workflow_views, restantes_views, import_views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('kanban/actualizar-estado/', views.kanban_actualizar_estado, name='kanban_actualizar_estado'),
    path('kanban/', kanban_views.kanban_view, name='kanban'),
    path('buscador/', buscador_views.buscador_global, name='buscador'),
    path('calculadora-retribucion/', calculadora_views.calculadora_retribucion, name='calculadora_retribucion'),
    path('cliente/<int:cliente_id>/', cliente_views.ficha_cliente, name='ficha_cliente'),
    path('calendario-fiscal/', calendario_views.calendario_fiscal, name='calendario_fiscal'),
    path('mailing-masivo/', mailing_views.mailing_masivo, name='mailing_masivo'),
    # Expedientes
    path('expedientes/', expediente_views.expediente_list, name='expediente_list'),
    path('expedientes/<int:pk>/', expediente_views.expediente_detail, name='expediente_detail'),
    # Facturación
    path('facturas/', factura_views.factura_list, name='factura_list'),
    path('facturas/<int:pk>/', factura_views.factura_detail, name='factura_detail'),
    # Documentos
    path('documentos/', documento_views.documento_list, name='documento_list'),
    path('documentos/subir/', documento_views.documento_upload, name='documento_upload'),
    path('documentos/subir/<int:cliente_id>/', documento_views.documento_upload_cliente, name='documento_upload_cliente'),
    # Notaría
    path('protocolos/', notaria_views.protocolo_list, name='protocolo_list'),
    path('protocolos/<int:pk>/', notaria_views.protocolo_detail, name='protocolo_detail'),
    path('escrituras/', notaria_views.escritura_list, name='escritura_list'),
    path('polizas/', notaria_views.poliza_list, name='poliza_list'),
    path('jurisdiccion-voluntaria/', notaria_views.ejv_list, name='ejv_list'),
    # Laboral
    path('trabajadores/', laboral_views.trabajador_list, name='trabajador_list'),
    path('trabajadores/<int:pk>/', laboral_views.trabajador_detail, name='trabajador_detail'),
    path('nominas/', laboral_views.nomina_list, name='nomina_list'),
    # Tráfico
    path('vehiculos/', trafico_views.vehiculo_list, name='vehiculo_list'),
    path('vehiculos/<int:pk>/', trafico_views.vehiculo_detail, name='vehiculo_detail'),
    path('multas/', trafico_views.multa_list, name='multa_list'),
    # Presupuestos / Workflows
    path('presupuestos/', workflow_views.presupuesto_list, name='presupuesto_list'),
    path('presupuestos/<int:pk>/convertir/', workflow_views.presupuesto_convertir, name='presupuesto_convertir'),
    # Exportación CSV
    path('exportar/<str:modelo>/', export_views.exportar_csv, name='exportar_csv'),
    # Alertas
    path('alertas/', restantes_views.alertas_list, name='alertas_list'),
    # Sustituciones
    path('sustituciones/', restantes_views.sustitucion_list, name='sustitucion_list'),
    path('sustituciones/<int:pk>/aplicar/', restantes_views.sustitucion_aplicar, name='sustitucion_aplicar'),
    # Certificados
    path('certificados/', restantes_views.certificados_vencer, name='certificados_list'),
    # RPA
    path('automatizaciones/', restantes_views.rpa_list, name='rpa_list'),
    # IA/ML
    path('ml-clasificacion/', restantes_views.ml_clasificacion, name='ml_clasificacion'),
    # Importación Excel/CSV
    path('importar/', import_views.importar_seleccionar, name='importar_seleccionar'),
    path('importar/<str:model_key>/', import_views.importar_subir, name='importar_subir'),
    path('importar-ejecutar/', import_views.importar_ejecutar, name='importar_ejecutar'),
]
