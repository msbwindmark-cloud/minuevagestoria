import csv
import io
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from facturacion.models import Factura
from expedientes.models import Expediente
from clientes.models import Cliente
from laboral.models import Nomina


@login_required
def exportar_csv(request, modelo):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{modelo}_{request.GET.get("q", "todos")}.csv"'
    writer = csv.writer(response)
    if modelo == 'facturas':
        writer.writerow(['Nº', 'Cliente', 'NIF', 'Fecha', 'Base', 'IVA', 'Total', 'Estado'])
        for f in Factura.objects.select_related('cliente').all():
            writer.writerow([f.numero, f.cliente.nombre_razon_social, f.cliente.nif_cif,
                           f.fecha_emision, f.base_imponible, f.iva, f.total, f.estado])
    elif modelo == 'expedientes':
        writer.writerow(['Código', 'Cliente', 'Tipo', 'Estado', 'Asignado', 'Fecha límite'])
        for e in Expediente.objects.select_related('cliente', 'asignado_a').all():
            writer.writerow([e.codigo, e.cliente.nombre_razon_social, e.tipo_tramite, e.estado,
                           str(e.asignado_a or ''), e.fecha_limite])
    elif modelo == 'clientes':
        writer.writerow(['Nombre', 'NIF', 'Tipo', 'Email', 'Teléfono', 'Activo'])
        for c in Cliente.objects.all():
            writer.writerow([c.nombre_razon_social, c.nif_cif, c.tipo, c.email, c.telefono, c.is_active])
    elif modelo == 'nominas':
        writer.writerow(['Trabajador', 'Empresa', 'Mes', 'Año', 'Bruto', 'Neto'])
        for n in Nomina.objects.select_related('trabajador__cliente_empresa').all():
            writer.writerow([f'{n.trabajador.nombre} {n.trabajador.apellidos}',
                           n.trabajador.cliente_empresa.nombre_razon_social, n.mes, n.anio, n.bruto, n.neto])
    return response
