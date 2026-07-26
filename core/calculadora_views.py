from decimal import Decimal, InvalidOperation
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from services.calculadora_retribucion import (
    calcular_vehiculo, calcular_seguro_medico, calcular_vales_comida,
    calcular_vivienda, calcular_prestamo, calcular_plan_pensiones,
    calcular_cheque_guarderia, calcular_formacion, calcular_completo,
    CalculoRetribucion,
)


def _decimal(val, default=Decimal('0')):
    try:
        return Decimal(str(val).replace(',', '.'))
    except (InvalidOperation, TypeError, ValueError):
        return default


@login_required
def calculadora_retribucion(request):
    resultado = None
    if request.method == 'POST':
        calculos = []

        if request.POST.get('vehiculo_valor'):
            v = _decimal(request.POST.get('vehiculo_valor'))
            uso = _decimal(request.POST.get('vehiculo_uso', '100'))
            if v > 0:
                calculos.append(calcular_vehiculo(v, uso))

        if request.POST.get('seguro_prima'):
            prima = _decimal(request.POST.get('seguro_prima'))
            familia = request.POST.get('seguro_familia') == 'on'
            num_fam = int(request.POST.get('seguro_num_familiares', '0') or '0')
            if prima > 0:
                calculos.append(calcular_seguro_medico(prima, cubre_familia=familia, num_familiares=num_fam))

        if request.POST.get('vales_dias'):
            dias = int(request.POST.get('vales_dias', '0') or '0')
            valor_dia = _decimal(request.POST.get('vales_valor_diario'))
            if dias > 0 and valor_dia > 0:
                calculos.append(calcular_vales_comida(dias, valor_dia))

        if request.POST.get('vivienda_catastral'):
            cat = _decimal(request.POST.get('vivienda_catastral'))
            revisado = request.POST.get('vivienda_revisado') == 'on'
            ref = request.POST.get('vivienda_referencia')
            ref_val = _decimal(ref) if ref else None
            if cat > 0:
                calculos.append(calcular_vivienda(cat, revisado=revisado, valor_referencia=ref_val))

        if request.POST.get('prestamo_capital'):
            cap = _decimal(request.POST.get('prestamo_capital'))
            interes = _decimal(request.POST.get('prestamo_interes'))
            meses = int(request.POST.get('prestamo_meses', '12') or '12')
            if cap > 0:
                calculos.append(calcular_prestamo(cap, interes / Decimal('100'), meses))

        if request.POST.get('pensiones_aportacion'):
            ap = _decimal(request.POST.get('pensiones_aportacion'))
            if ap > 0:
                calculos.append(calcular_plan_pensiones(ap))

        if request.POST.get('guarderia_importe'):
            imp = _decimal(request.POST.get('guarderia_importe'))
            if imp > 0:
                calculos.append(calcular_cheque_guarderia(imp))

        if request.POST.get('formacion_coste'):
            coste = _decimal(request.POST.get('formacion_coste'))
            relacionado = request.POST.get('formacion_relacion') == 'on'
            if coste > 0:
                calculos.append(calcular_formacion(coste, relacion_puesto=relacionado))

        if calculos:
            resultado = calcular_completo(calculos)

    ctx = {'resultado': resultado}
    from django.template.defaultfilters import floatformat
    ctx['floatformat'] = floatformat
    return render(request, 'core/calculadora_retribucion.html', ctx)
