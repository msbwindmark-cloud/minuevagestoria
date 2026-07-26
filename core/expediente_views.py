from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from expedientes.models import Expediente, TimeEntry
from .crud_mixins import render_list, render_detail


@login_required
def expediente_list(request):
    qs = Expediente.objects.select_related('cliente', 'asignado_a').all()
    tipo = request.GET.get('tipo')
    estado = request.GET.get('estado')
    q = request.GET.get('q')
    if tipo:
        qs = qs.filter(tipo_tramite=tipo)
    if estado:
        qs = qs.filter(estado=estado)
    if q:
        qs = qs.filter(Q(cliente__nombre_razon_social__icontains=q) | Q(codigo__icontains=q))
    ctx = {
        'object_list': qs,
        'tipos': Expediente.TIPO_TRAMITE_CHOICES,
        'estados': Expediente.ESTADO_CHOICES,
        'filtro_tipo': tipo,
        'filtro_estado': estado,
    }
    return render(request, 'core/expediente_list.html', ctx)


@login_required
def expediente_detail(request, pk):
    obj = get_object_or_404(Expediente.objects.select_related('cliente', 'asignado_a'), pk=pk)
    time_entries = TimeEntry.objects.filter(expediente=obj).select_related('usuario')
    total_horas = sum(t.duracion_minutos or 0 for t in time_entries)
    return render(request, 'core/expediente_detail.html', {
        'object': obj, 'time_entries': time_entries, 'total_horas': total_horas,
    })
