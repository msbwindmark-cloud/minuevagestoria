from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'clientes', views.ClienteViewSet)
router.register(r'certificados-digitales', views.CertificadoDigitalViewSet)
router.register(r'notas-rapidas', views.NotaRapidaViewSet)
router.register(r'expedientes', views.ExpedienteViewSet)
router.register(r'historial-expedientes', views.HistorialExpedienteViewSet)
router.register(r'time-entries', views.TimeEntryViewSet)
router.register(r'facturas', views.FacturaViewSet)
router.register(r'lineas-factura', views.LineaFacturaViewSet)
router.register(r'cobros-recurrentes', views.CobroRecurrenteViewSet)
router.register(r'protocolos', views.ProtocoloViewSet)
router.register(r'escrituras', views.EscrituraViewSet)
router.register(r'vencimientos', views.VencimientoViewSet)
router.register(r'presupuestos', views.PresupuestoViewSet)
router.register(r'plantillas-comunicacion', views.PlantillaComunicacionViewSet)
router.register(r'documentos', views.DocumentoViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', include('rest_framework.urls')),
]
