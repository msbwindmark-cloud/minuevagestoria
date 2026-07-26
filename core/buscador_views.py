from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from clientes.models import Cliente
from expedientes.models import Expediente
from facturacion.models import Factura
from documentos.models import Documento
from notaria.models import Protocolo


@login_required
def buscador_global(request):
    q = request.GET.get('q', '').strip()
    resultados = {
        'clientes': [],
        'expedientes': [],
        'facturas': [],
        'documentos': [],
        'protocolos': [],
        'total': 0,
    }

    if q:
        resultados['clientes'] = Cliente.objects.filter(
            Q(nombre_razon_social__icontains=q) | Q(nif_cif__icontains=q) | Q(email__icontains=q)
        )[:10]

        resultados['expedientes'] = Expediente.objects.filter(
            Q(codigo__icontains=q) | Q(descripcion__icontains=q) | Q(cliente__nombre_razon_social__icontains=q)
        ).select_related('cliente')[:10]

        resultados['facturas'] = Factura.objects.filter(
            Q(numero__icontains=q) | Q(cliente__nombre_razon_social__icontains=q)
        ).select_related('cliente')[:10]

        resultados['documentos'] = Documento.objects.filter(
            Q(descripcion__icontains=q) | Q(cliente__nombre_razon_social__icontains=q)
        ).select_related('cliente')[:10]

        resultados['protocolos'] = Protocolo.objects.filter(
            Q(tipo_acto__icontains=q) | Q(cliente__nombre_razon_social__icontains=q)
        ).select_related('cliente')[:10]

        resultados['total'] = sum(len(resultados[k]) for k in ('clientes', 'expedientes', 'facturas', 'documentos', 'protocolos'))

    return render(request, 'core/buscador.html', {'resultados': resultados, 'q': q})
