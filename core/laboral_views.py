from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from laboral.models import Trabajador, Nomina, ContratoLaboral, BajaMedica


@login_required
def trabajador_list(request):
    qs = Trabajador.objects.select_related('cliente_empresa').all()
    q = request.GET.get('q')
    if q:
        qs = qs.filter(Q(nombre__icontains=q) | Q(apellidos__icontains=q) | Q(nif__icontains=q))
    return render(request, 'core/trabajador_list.html', {'object_list': qs})


@login_required
def trabajador_detail(request, pk):
    obj = get_object_or_404(Trabajador.objects.select_related('cliente_empresa'), pk=pk)
    nominas = Nomina.objects.filter(trabajador=obj).order_by('-fecha')
    contratos = ContratoLaboral.objects.filter(trabajador=obj)
    bajas = BajaMedica.objects.filter(trabajador=obj)
    return render(request, 'core/trabajador_detail.html', {
        'object': obj, 'nominas': nominas, 'contratos': contratos, 'bajas': bajas,
    })


@login_required
def nomina_list(request):
    qs = Nomina.objects.select_related('trabajador__cliente_empresa').all()
    return render(request, 'core/nomina_list.html', {'object_list': qs})
