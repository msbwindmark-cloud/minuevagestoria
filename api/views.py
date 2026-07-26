from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from clientes.models import Cliente, CertificadoDigital, NotaRapida
from expedientes.models import Expediente, HistorialExpediente, TimeEntry
from facturacion.models import Factura, LineaFactura, CobroRecurrente
from notaria.models import Protocolo, Escritura
from calendario_fiscal.models import Vencimiento
from presupuestos.models import Presupuesto
from comunicaciones.models import PlantillaComunicacion
from documentos.models import Documento
from .serializers import (
    ClienteSerializer, CertificadoDigitalSerializer, NotaRapidaSerializer,
    ExpedienteSerializer, HistorialExpedienteSerializer, TimeEntrySerializer,
    FacturaSerializer, LineaFacturaSerializer, CobroRecurrenteSerializer,
    ProtocoloSerializer, EscrituraSerializer,
    VencimientoSerializer, PresupuestoSerializer,
    PlantillaComunicacionSerializer, DocumentoSerializer,
)


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['tipo', 'is_active']
    search_fields = ['nombre_razon_social', 'nif_cif', 'email', 'telefono']
    ordering_fields = ['nombre_razon_social', 'created_at']


class CertificadoDigitalViewSet(viewsets.ModelViewSet):
    queryset = CertificadoDigital.objects.all()
    serializer_class = CertificadoDigitalSerializer
    filterset_fields = ['activo', 'cliente']


class NotaRapidaViewSet(viewsets.ModelViewSet):
    queryset = NotaRapida.objects.all()
    serializer_class = NotaRapidaSerializer
    filterset_fields = ['cliente', 'tipo', 'tarea_pendiente']


class ExpedienteViewSet(viewsets.ModelViewSet):
    queryset = Expediente.objects.select_related('cliente', 'asignado_a').all()
    serializer_class = ExpedienteSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['estado', 'tipo_tramite', 'cliente', 'asignado_a']
    search_fields = ['codigo', 'cliente__nombre_razon_social', 'descripcion']
    ordering_fields = ['created_at', 'fecha_limite', 'codigo']


class HistorialExpedienteViewSet(viewsets.ModelViewSet):
    queryset = HistorialExpediente.objects.select_related('expediente', 'usuario').all()
    serializer_class = HistorialExpedienteSerializer
    filterset_fields = ['expediente', 'usuario']


class TimeEntryViewSet(viewsets.ModelViewSet):
    queryset = TimeEntry.objects.select_related('usuario', 'cliente').all()
    serializer_class = TimeEntrySerializer
    filterset_fields = ['usuario', 'cliente', 'facturable', 'expediente']


class FacturaViewSet(viewsets.ModelViewSet):
    queryset = Factura.objects.select_related('cliente').all()
    serializer_class = FacturaSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['tipo', 'estado', 'cliente', 'metodo_pago']
    search_fields = ['numero', 'cliente__nombre_razon_social']
    ordering_fields = ['fecha_emision', 'total', 'numero']


class LineaFacturaViewSet(viewsets.ModelViewSet):
    queryset = LineaFactura.objects.all()
    serializer_class = LineaFacturaSerializer
    filterset_fields = ['factura']


class CobroRecurrenteViewSet(viewsets.ModelViewSet):
    queryset = CobroRecurrente.objects.all()
    serializer_class = CobroRecurrenteSerializer
    filterset_fields = ['cliente', 'activo', 'periodo']


class ProtocoloViewSet(viewsets.ModelViewSet):
    queryset = Protocolo.objects.select_related('cliente', 'notario').all()
    serializer_class = ProtocoloSerializer
    filterset_fields = ['cliente', 'notario', 'anyo']
    search_fields = ['tipo_acto', 'cliente__nombre_razon_social']


class EscrituraViewSet(viewsets.ModelViewSet):
    queryset = Escritura.objects.select_related('protocolo').all()
    serializer_class = EscrituraSerializer
    filterset_fields = ['estado', 'protocolo']


class VencimientoViewSet(viewsets.ModelViewSet):
    queryset = Vencimiento.objects.select_related('cliente').all()
    serializer_class = VencimientoSerializer
    filterset_fields = ['cliente', 'estado', 'modelo_oficial']
    ordering_fields = ['fecha_limite']


class PresupuestoViewSet(viewsets.ModelViewSet):
    queryset = Presupuesto.objects.select_related('cliente').all()
    serializer_class = PresupuestoSerializer
    filterset_fields = ['cliente', 'estado']
    search_fields = ['numero', 'asunto', 'cliente__nombre_razon_social']


class PlantillaComunicacionViewSet(viewsets.ModelViewSet):
    queryset = PlantillaComunicacion.objects.all()
    serializer_class = PlantillaComunicacionSerializer
    filterset_fields = ['canal', 'activo']


class DocumentoViewSet(viewsets.ModelViewSet):
    queryset = Documento.objects.select_related('cliente', 'expediente').all()
    serializer_class = DocumentoSerializer
    filterset_fields = ['cliente', 'expediente', 'tipo', 'visible_cliente']
    search_fields = ['descripcion', 'cliente__nombre_razon_social']
