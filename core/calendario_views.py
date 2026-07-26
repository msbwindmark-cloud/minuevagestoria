from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Q
from django.utils import timezone
from calendario_fiscal.models import Vencimiento, AlertaFiscal
from datetime import timedelta


@login_required
def calendario_fiscal(request):
    hoy = timezone.now().date()
    inicio_mes = hoy.replace(day=1)
    if hoy.month == 12:
        fin_mes = hoy.replace(year=hoy.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        fin_mes = hoy.replace(month=hoy.month + 1, day=1) - timedelta(days=1)

    vencimientos_mes = Vencimiento.objects.filter(
        fecha_limite__gte=inicio_mes, fecha_limite__lte=fin_mes,
    ).select_related('cliente').order_by('fecha_limite')

    vencimientos_proximos = Vencimiento.objects.filter(
        estado='PENDIENTE', fecha_limite__gte=hoy, fecha_limite__lte=hoy + timedelta(days=15),
    ).select_related('cliente').order_by('fecha_limite')

    vencidos = Vencimiento.objects.filter(estado='PENDIENTE', fecha_limite__lt=hoy)

    alertas_criticas = AlertaFiscal.objects.filter(resuelta=False, severidad__in=['ALTA', 'CRITICA'])

    resumen_modelos = Vencimiento.objects.values('modelo_oficial').annotate(
        total=Count('id'), pendientes=Count('id', filter=Q(estado='PENDIENTE')),
    ).order_by('modelo_oficial')

    ctx = {
        'hoy': hoy,
        'inicio_mes': inicio_mes,
        'fin_mes': fin_mes,
        'vencimientos_mes': vencimientos_mes,
        'vencimientos_proximos': vencimientos_proximos,
        'vencidos': vencidos,
        'alertas_criticas': alertas_criticas,
        'resumen_modelos': resumen_modelos,
    }
    return render(request, 'core/calendario_fiscal.html', ctx)
