from rest_framework import serializers
from clientes.models import Cliente, CertificadoDigital, NotaRapida
from expedientes.models import Expediente, HistorialExpediente, TimeEntry
from facturacion.models import Factura, LineaFactura, CobroRecurrente
from notaria.models import Protocolo, Escritura
from calendario_fiscal.models import Vencimiento
from presupuestos.models import Presupuesto
from comunicaciones.models import PlantillaComunicacion
from documentos.models import Documento


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'


class CertificadoDigitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = CertificadoDigital
        fields = '__all__'


class NotaRapidaSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotaRapida
        fields = '__all__'


class ExpedienteSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source='cliente.nombre_razon_social', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = Expediente
        fields = '__all__'


class HistorialExpedienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistorialExpediente
        fields = '__all__'


class TimeEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeEntry
        fields = '__all__'


class FacturaSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source='cliente.nombre_razon_social', read_only=True)

    class Meta:
        model = Factura
        fields = '__all__'


class LineaFacturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = LineaFactura
        fields = '__all__'


class CobroRecurrenteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CobroRecurrente
        fields = '__all__'


class ProtocoloSerializer(serializers.ModelSerializer):
    class Meta:
        model = Protocolo
        fields = '__all__'


class EscrituraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Escritura
        fields = '__all__'


class VencimientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vencimiento
        fields = '__all__'


class PresupuestoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Presupuesto
        fields = '__all__'


class PlantillaComunicacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlantillaComunicacion
        fields = '__all__'


class DocumentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Documento
        fields = '__all__'
