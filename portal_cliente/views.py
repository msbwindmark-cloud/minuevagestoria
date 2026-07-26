from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from clientes.models import Cliente
from expedientes.models import Expediente
from documentos.models import Documento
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
        'mensajes': MensajePortal.objects.filter(cliente=cliente).order_by('-fecha_envio'),
        'config': config,
    }
    return render(request, 'portal_cliente/dashboard.html', context)
