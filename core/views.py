import json
from decimal import Decimal
from datetime import datetime
import urllib.request
import urllib.error
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required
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


@staff_member_required
@require_POST
def kanban_actualizar_estado(request):
    data = json.loads(request.body)
    exp_id = data.get('id')
    nuevo_estado = data.get('estado')
    estados_validos = [c[0] for c in Expediente._meta.get_field('estado').choices]
    if exp_id and nuevo_estado in estados_validos:
        Expediente.objects.filter(pk=exp_id).update(estado=nuevo_estado)
        return JsonResponse({'ok': True})
    return JsonResponse({'ok': False, 'error': 'Datos inválidos'}, status=400)


def home(request):
    now = datetime.now()
    dias = ['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo']
    meses = ['Enero','Febrero','Marzo','Abril','Mayo','Junio',
             'Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']

    try:
        req = urllib.request.Request('https://wttr.in?format=%t', headers={'User-Agent': 'curl/7.68.0'})
        with urllib.request.urlopen(req, timeout=5) as resp:
            temperatura = resp.read().decode('utf-8').strip()
    except Exception:
        temperatura = '--'

    context = {
        'fecha_completa': f"{dias[now.weekday()]}, {now.day} de {meses[now.month-1]} de {now.year}",
        'hora_actual': now.strftime('%H:%M:%S'),
        'temperatura': temperatura,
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
