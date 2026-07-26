from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from documentos.models import Documento
from expedientes.models import Expediente
from clientes.models import Cliente


@login_required
def documento_list(request):
    qs = Documento.objects.select_related('cliente', 'expediente').all()
    q = request.GET.get('q')
    tipo = request.GET.get('tipo')
    if q:
        qs = qs.filter(Q(cliente__nombre_razon_social__icontains=q) | Q(descripcion__icontains=q))
    if tipo:
        qs = qs.filter(tipo=tipo)
    ctx = {
        'object_list': qs,
    }
    return render(request, 'core/documento_list.html', ctx)


@login_required
def documento_upload(request):
    if request.method == 'POST':
        cliente_id = request.POST.get('cliente')
        archivo = request.FILES.get('archivo')
        tipo = request.POST.get('tipo', 'OTRO')
        descripcion = request.POST.get('descripcion', '')
        expediente_id = request.POST.get('expediente')
        if archivo and cliente_id:
            Documento.objects.create(
                cliente_id=cliente_id, archivo=archivo, tipo=tipo,
                descripcion=descripcion, subido_por=request.user,
                expediente_id=expediente_id or None,
            )
            messages.success(request, 'Documento subido correctamente')
            return redirect('core:documento_list')
    clientes = Cliente.objects.filter(is_active=True)
    expedientes = Expediente.objects.all()[:50]
    return render(request, 'core/documento_upload.html', {
        'clientes': clientes, 'expedientes': expedientes,
    })


@login_required
def documento_upload_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, pk=cliente_id)
    if request.method == 'POST':
        archivo = request.FILES.get('archivo')
        tipo = request.POST.get('tipo', 'OTRO')
        descripcion = request.POST.get('descripcion', '')
        expediente_id = request.POST.get('expediente')
        if archivo:
            Documento.objects.create(
                cliente=cliente, archivo=archivo, tipo=tipo,
                descripcion=descripcion, subido_por=request.user,
                expediente_id=expediente_id or None,
            )
            messages.success(request, 'Documento subido correctamente')
        return redirect('core:documento_list')
    expedientes = Expediente.objects.filter(cliente=cliente)
    return render(request, 'core/documento_upload.html', {
        'cliente': cliente, 'expedientes': expedientes, 'clientes': None,
    })
