from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from clientes.models import Cliente
from expedientes.models import Expediente, TimeEntry
from facturacion.models import Factura
from calendario_fiscal.models import Vencimiento, AlertaFiscal
from notaria.models import Protocolo
from documentos.models import Documento
from comunicaciones.models import HistorialComunicacion
from presupuestos.models import Presupuesto
from laboral.models import Trabajador
from trafico.models import Vehiculo, Multa


@login_required
def ficha_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)

    expedientes = Expediente.objects.filter(cliente=cliente).select_related('asignado_a')
    facturas = Factura.objects.filter(cliente=cliente).order_by('-fecha_emision')[:10]
    vencimientos = Vencimiento.objects.filter(cliente=cliente).order_by('fecha_limite')[:10]
    alertas = AlertaFiscal.objects.filter(cliente=cliente, resuelta=False)[:5]
    documentos = Documento.objects.filter(cliente=cliente).order_by('-fecha_subida')[:10]
    comunicaciones = HistorialComunicacion.objects.filter(cliente=cliente).order_by('-fecha_envio')[:10]
    presupuestos = Presupuesto.objects.filter(cliente=cliente).order_by('-created_at')[:5]
    protocolos = Protocolo.objects.filter(cliente=cliente).order_by('-fecha')[:5]
    trabajadores = Trabajador.objects.filter(cliente_empresa=cliente)
    vehiculos = Vehiculo.objects.filter(cliente=cliente)
    time_entries = TimeEntry.objects.filter(cliente=cliente).select_related('usuario')[:10]

    total_horas = TimeEntry.objects.filter(cliente=cliente).aggregate(
        total=Sum('duracion_minutos'))['total'] or 0
    total_facturado = Factura.objects.filter(cliente=cliente, estado='PAGADA').aggregate(
        total=Sum('total'))['total'] or 0

    ctx = {
        'cliente': cliente,
        'expedientes': expedientes,
        'facturas': facturas,
        'vencimientos': vencimientos,
        'alertas': alertas,
        'documentos': documentos,
        'comunicaciones': comunicaciones,
        'presupuestos': presupuestos,
        'protocolos': protocolos,
        'trabajadores': trabajadores,
        'vehiculos': vehiculos,
        'time_entries': time_entries,
        'total_horas': total_horas,
        'total_facturado': total_facturado,
        'exp_count': expedientes.count(),
        'fact_count': Factura.objects.filter(cliente=cliente).count(),
        'venc_count': vencimientos.count(),
        'doc_count': documentos.count(),
    }
    return render(request, 'core/ficha_cliente.html', ctx)
