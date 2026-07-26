import json
from decimal import Decimal
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from clientes.models import Cliente
from expedientes.models import Expediente
from facturacion.models import Factura
from calendario_fiscal.models import Vencimiento, AlertaFiscal
from notaria.models import Protocolo


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


@login_required
def home(request):
    context = {
        'total_clientes': Cliente.objects.filter(is_active=True).count(),
        'expedientes_pendientes': Expediente.objects.exclude(estado='FINALIZADO').exclude(estado='CANCELADO').count(),
        'facturas_pendientes': Factura.objects.filter(estado='PENDIENTE').count(),
        'vencimientos_proximos': Vencimiento.objects.filter(estado='PENDIENTE', fecha_limite__isnull=False).order_by('fecha_limite')[:10],
        'alertas_criticas': AlertaFiscal.objects.filter(severidad__in=['ALTA', 'CRITICA'], resuelta=False)[:5],
        'total_protocolos': Protocolo.objects.count(),
        'ingresos_mes': float(Factura.objects.filter(tipo='EMITIDA', estado='PAGADA').aggregate(total=Sum('total'))['total'] or 0),
        'expedientes_por_estado': json.dumps(list(
            Expediente.objects.values('estado').annotate(count=Count('id')).order_by('estado')
        ), cls=DecimalEncoder),
        'clientes_por_tipo': json.dumps(list(
            Cliente.objects.values('tipo').annotate(count=Count('id')).order_by('tipo')
        )),
        'facturas_por_estado': json.dumps(list(
            Factura.objects.values('estado').annotate(count=Count('id'), total=Sum('total')).order_by('estado')
        ), cls=DecimalEncoder),
    }
    return render(request, 'core/home.html', context)
