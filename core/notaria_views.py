from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from notaria.models import Protocolo, Escritura, Otorgante, Poliza, ExpedienteJurisdiccion


@login_required
def protocolo_list(request):
    qs = Protocolo.objects.select_related('cliente').all()
    q = request.GET.get('q')
    if q:
        qs = qs.filter(Q(cliente__nombre_razon_social__icontains=q) | Q(numero_protocolo__icontains=q))
    return render(request, 'core/protocolo_list.html', {'object_list': qs})


@login_required
def protocolo_detail(request, pk):
    obj = get_object_or_404(Protocolo.objects.select_related('cliente'), pk=pk)
    escrituras = Escritura.objects.filter(protocolo=obj).select_related('cliente')
    otorgantes = Otorgante.objects.filter(escritura__protocolo=obj).distinct()
    return render(request, 'core/protocolo_detail.html', {
        'object': obj, 'escrituras': escrituras, 'otorgantes': otorgantes,
    })


@login_required
def escritura_list(request):
    qs = Escritura.objects.select_related('cliente', 'protocolo').all()
    return render(request, 'core/escritura_list.html', {'object_list': qs})


@login_required
def poliza_list(request):
    qs = Poliza.objects.select_related('cliente').all()
    return render(request, 'core/poliza_list.html', {'object_list': qs})


@login_required
def ejv_list(request):
    qs = ExpedienteJurisdiccion.objects.select_related('cliente').all()
    return render(request, 'core/ejv_list.html', {'object_list': qs})
