import json
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from clientes.models import Cliente
from comunicaciones.models import HistorialComunicacion
from comunicaciones.models import PlantillaComunicacion


@login_required
def mailing_masivo(request):
    resultados = None
    if request.method == 'POST':
        filtro_tipo = request.POST.get('filtro_tipo', '')
        filtro_tags = request.POST.get('filtro_tags', '')
        canal = request.POST.get('canal', 'EMAIL')
        plantilla_id = request.POST.get('plantilla')
        asunto = request.POST.get('asunto', '')
        cuerpo = request.POST.get('cuerpo', '')

        clientes_qs = Cliente.objects.filter(is_active=True)
        if filtro_tipo:
            clientes_qs = clientes_qs.filter(tipo=filtro_tipo)
        if filtro_tags:
            for tag in filtro_tags.split(','):
                clientes_qs = clientes_qs.filter(tags__icontains=tag.strip())

        enviados = 0
        errores = 0
        for cliente in clientes_qs:
            destino = cliente.email if canal == 'EMAIL' else cliente.telefono
            if not destino:
                errores += 1
                continue
            HistorialComunicacion.objects.create(
                cliente=cliente, canal=canal, asunto=asunto,
                mensaje=cuerpo, estado='ENVIADO',
                enviado_por=request.user, destinatario=destino,
            )
            enviados += 1

        resultados = {'enviados': enviados, 'errores': errores, 'total': clientes_qs.count()}
        messages.success(request, f'Envío completado: {enviados} enviados, {errores} errores')

    plantillas = PlantillaComunicacion.objects.filter(activo=True)
    tipos_cliente = Cliente._meta.get_field('tipo').choices
    return render(request, 'core/mailing_masivo.html', {
        'plantillas': plantillas,
        'tipos_cliente': tipos_cliente,
        'resultados': resultados,
    })
