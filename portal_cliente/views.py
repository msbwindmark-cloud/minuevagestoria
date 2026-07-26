from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from clientes.models import Cliente
from expedientes.models import Expediente
from facturacion.models import Factura
from documentos.models import Documento
from comunicaciones.models import HistorialComunicacion
from .models import PortalClienteConfig, MensajePortal, DocumentoSubidoCliente


@login_required
def portal_view(request):
    cliente_id = request.session.get('cliente_portal_id')
    if not cliente_id:
        messages.error(request, 'Acceso no autorizado')
        return redirect('core:home')
    cliente = get_object_or_404(Cliente, id=cliente_id)
    config = get_object_or_404(PortalClienteConfig, cliente=cliente, activo=True)
    context = {
        'cliente': cliente,
        'expedientes': Expediente.objects.filter(cliente=cliente).order_by('-created_at') if config.puede_ver_expedientes else [],
        'documentos': Documento.objects.filter(cliente=cliente, visible_cliente=True).order_by('-fecha_subida') if config.puede_descargar_documentos else [],
        'facturas': Factura.objects.filter(cliente=cliente).order_by('-fecha_emision') if config.puede_ver_expedientes else [],
        'mensajes': MensajePortal.objects.filter(cliente=cliente).order_by('-fecha_envio'),
        'config': config,
    }
    return render(request, 'portal_cliente/dashboard.html', context)


@login_required
def portal_enviar_mensaje(request):
    cliente_id = request.session.get('cliente_portal_id')
    if not cliente_id:
        return redirect('core:home')
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == 'POST':
        asunto = request.POST.get('asunto', '')
        mensaje = request.POST.get('mensaje', '')
        if asunto and mensaje:
            MensajePortal.objects.create(cliente=cliente, asunto=asunto, mensaje=mensaje, es_cliente=True)
            HistorialComunicacion.objects.create(
                cliente=cliente, canal='EMAIL', asunto=asunto,
                mensaje=mensaje, estado='ENVIADO', destinatario=cliente.email,
            )
            messages.success(request, 'Mensaje enviado correctamente')
        return redirect('portal_cliente:dashboard')
    return redirect('portal_cliente:dashboard')


@login_required
def portal_subir_documento(request):
    cliente_id = request.session.get('cliente_portal_id')
    if not cliente_id:
        return redirect('core:home')
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == 'POST':
        archivo = request.FILES.get('archivo')
        tipo = request.POST.get('tipo', 'OTRO')
        descripcion = request.POST.get('descripcion', '')
        if archivo:
            DocumentoSubidoCliente.objects.create(cliente=cliente, archivo=archivo, tipo=tipo, descripcion=descripcion)
            Documento.objects.create(cliente=cliente, archivo=archivo, tipo=tipo, descripcion=descripcion, visible_cliente=True)
            messages.success(request, 'Documento subido correctamente. El gestor lo revisará.')
        return redirect('portal_cliente:dashboard')
    return redirect('portal_cliente:dashboard')
