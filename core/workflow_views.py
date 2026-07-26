from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from presupuestos.models import Presupuesto
from expedientes.models import Expediente
from facturacion.models import Factura


@login_required
def presupuesto_convertir(request, pk):
    presupuesto = get_object_or_404(Presupuesto.objects.select_related('cliente'), pk=pk)
    if request.method == 'POST':
        expediente = Expediente.objects.create(
            codigo=f'EXP-{timezone.now().strftime("%Y%m%d%H%M%S")}',
            cliente=presupuesto.cliente,
            tipo_tramite='OTRO',
            estado='PENDIENTE',
            asignado_a=request.user,
            notas=f'Convertido desde presupuesto {presupuesto.id}',
        )
        presupuesto.expediente_generado = expediente
        presupuesto.estado = 'ACEPTADO'
        presupuesto.save()
        messages.success(request, f'Expediente {expediente.codigo} creado desde presupuesto')
        return redirect('core:expediente_detail', pk=expediente.id)
    return render(request, 'core/presupuesto_convertir.html', {
        'presupuesto': presupuesto,
    })


@login_required
def presupuesto_list(request):
    qs = Presupuesto.objects.select_related('cliente').all().order_by('-created_at')
    return render(request, 'core/presupuesto_list.html', {'object_list': qs})
