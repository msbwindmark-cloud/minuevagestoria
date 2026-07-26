from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from expedientes.models import Expediente
import json


@login_required
def kanban_view(request):
    columns = [
        ('PENDIENTE_DOC', 'Pendiente de Documentación', 'warning'),
        ('DOC_RECIBIDA', 'Documentación Recibida', 'info'),
        ('EN_PROCESO', 'En Proceso', 'primary'),
        ('PRESENTADO', 'Presentado en Organismo', 'purple'),
        ('FINALIZADO', 'Finalizado', 'success'),
        ('CANCELADO', 'Cancelado', 'danger'),
    ]

    column_data = []
    for estado_key, estado_label, color in columns:
        expedientes = Expediente.objects.filter(estado=estado_key).select_related('cliente', 'asignado_a')[:20]
        column_data.append({
            'estado': estado_key,
            'label': estado_label,
            'color': color,
            'expedientes': expedientes,
            'count': expedientes.count(),
        })

    return render(request, 'core/kanban.html', {'columns': column_data})
