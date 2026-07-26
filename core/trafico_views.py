from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from trafico.models import Vehiculo, Multa


@login_required
def vehiculo_list(request):
    qs = Vehiculo.objects.select_related('cliente').all()
    q = request.GET.get('q')
    if q:
        qs = qs.filter(Q(matricula__icontains=q) | Q(cliente__nombre_razon_social__icontains=q))
    return render(request, 'core/vehiculo_list.html', {'object_list': qs})


@login_required
def vehiculo_detail(request, pk):
    obj = get_object_or_404(Vehiculo.objects.select_related('cliente'), pk=pk)
    multas = Multa.objects.filter(vehiculo=obj)
    return render(request, 'core/vehiculo_detail.html', {'object': obj, 'multas': multas})


@login_required
def multa_list(request):
    qs = Multa.objects.select_related('vehiculo__cliente').all()
    return render(request, 'core/multa_list.html', {'object_list': qs})
