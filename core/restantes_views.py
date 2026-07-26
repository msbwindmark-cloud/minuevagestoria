from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from calendario_fiscal.models import AlertaFiscal, Vencimiento
from expedientes.models import Sustitucion, Expediente
from firma.models import SolicitudFirma
from clientes.models import CertificadoDigital
from automatizaciones.models import TareaRPA, WebhookEndpoint


@login_required
def alertas_list(request):
    alertas = AlertaFiscal.objects.select_related('cliente').filter(resuelta=False).order_by('-severidad', '-fecha_alerta')
    q = request.GET.get('q')
    severidad = request.GET.get('severidad')
    if q:
        alertas = alertas.filter(Q(cliente__nombre_razon_social__icontains=q) | Q(mensaje__icontains=q))
    if severidad:
        alertas = alertas.filter(severidad=severidad)
    return render(request, 'core/alertas_list.html', {
        'object_list': alertas,
        'severidad_choices': AlertaFiscal.SEVERIDAD_CHOICES if hasattr(AlertaFiscal, 'SEVERIDAD_CHOICES') else [],
    })


@login_required
def sustitucion_list(request):
    qs = Sustitucion.objects.select_related('gestor_origen', 'gestor_destino').all().order_by('-fecha_inicio')
    return render(request, 'core/sustitucion_list.html', {'object_list': qs})


@login_required
def sustitucion_aplicar(request, pk):
    s = get_object_or_404(Sustitucion, pk=pk)
    if not s.activa:
        messages.warning(request, 'Esta sustitución ya no está activa')
    else:
        count = s.aplicar()
        messages.success(request, f'Sustitución aplicada: {count} expedientes reasignados a {s.gestor_destino}')
    return redirect('core:sustitucion_list')


@login_required
def certificados_vencer(request):
    from datetime import timedelta, date
    hoy = date.today()
    proximos = CertificadoDigital.objects.filter(activo=True, fecha_expiracion__gte=hoy,
                                                 fecha_expiracion__lte=hoy + timedelta(days=45))
    return render(request, 'core/certificados_list.html', {
        'proximos': proximos,
        'vencidos': CertificadoDigital.objects.filter(activo=True, fecha_expiracion__lt=hoy),
    })


@login_required
def rpa_list(request):
    tareas = TareaRPA.objects.all().order_by('-created_at')
    webhooks = WebhookEndpoint.objects.all()
    return render(request, 'core/rpa_list.html', {
        'tareas': tareas, 'webhooks': webhooks,
    })


@login_required
def ml_clasificacion(request):
    from services.ml_classifier import clasificar_gasto, CATEGORIAS
    from facturacion.models import LineaFactura
    stats = []
    for linea in LineaFactura.objects.values('descripcion').annotate(total=Count('id')).order_by('-total')[:30]:
        stats.append({'concepto': linea['descripcion'], 'total': linea['total'],
                     'clasificacion': clasificar_gasto(linea['descripcion'])})
    return render(request, 'core/ml_clasificacion.html', {'stats': stats, 'categorias': CATEGORIAS})
