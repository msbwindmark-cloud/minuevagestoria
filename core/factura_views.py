from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from facturacion.models import Factura
from comunicaciones.models import HistorialComunicacion


@login_required
def factura_list(request):
    qs = Factura.objects.select_related('cliente').all()
    q = request.GET.get('q')
    estado = request.GET.get('estado')
    tipo = request.GET.get('tipo')
    if q:
        qs = qs.filter(Q(cliente__nombre_razon_social__icontains=q) | Q(numero__icontains=q))
    if estado:
        qs = qs.filter(estado=estado)
    if tipo:
        qs = qs.filter(tipo=tipo)
    ctx = {
        'object_list': qs,
        'total_pendiente': qs.filter(estado='PENDIENTE').aggregate(t=Sum('total'))['t'] or 0,
        'total_pagado': qs.filter(estado='PAGADA').aggregate(t=Sum('total'))['t'] or 0,
    }
    return render(request, 'core/factura_list.html', ctx)


@login_required
def factura_detail(request, pk):
    obj = get_object_or_404(Factura.objects.select_related('cliente'), pk=pk)
    lineas = obj.lineas.all()
    comunicaciones = HistorialComunicacion.objects.filter(cliente=obj.cliente).order_by('-fecha_envio')[:5]
    return render(request, 'core/factura_detail.html', {
        'object': obj, 'lineas': lineas, 'comunicaciones': comunicaciones,
    })
