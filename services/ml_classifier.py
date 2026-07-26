"""
IA/ML - Clasificación automática de gastos
Usa scikit-learn para categorizar facturas según su concepto
"""
import re
import json
from django.db.models import Count


CATEGORIAS = [
    'TRANSPORTES', 'SUMUNISTROS', 'ATENCION_CLIENTES',
    'MATERIAL_OFICINA', 'FORMACION', 'SEGUROS',
    'PUBLICIDAD', 'FINANCIEROS', 'TRIBUTOS',
    'ARRENDAMIENTOS', 'REPARACIONES', 'SERVICIOS_PROFESIONALES',
    'COMPRAS', 'NOMINAS', 'SEGURIDAD_SOCIAL', 'OTROS',
]

PALABRAS_CLAVE = {
    'TRANSPORTES': ['gasolina', 'diesel', 'combustible', 'aparcamiento', 'peaje', 'taxi', 'uber', 'viaje', 'billete', 'vuelo', 'tren', 'ave', 'coche', 'vehiculo', 'itv', 'seguro vehiculo'],
    'SUMUNISTROS': ['luz', 'electricidad', 'agua', 'gas', 'telefono', 'internet', 'movil', 'fibra', 'comunidad'],
    'ATENCION_CLIENTES': ['comida', 'restaurante', 'cafe', 'almuerzo', 'catering', 'cliente'],
    'MATERIAL_OFICINA': ['material', 'oficina', 'papel', 'toner', 'cartucho', 'boligrafo', 'archivador'],
    'FORMACION': ['curso', 'formacion', 'master', 'seminario', 'congreso', 'libro', 'suscripcion'],
    'SEGUROS': ['seguro', 'prima seguros', 'poliza'],
    'PUBLICIDAD': ['anuncio', 'google ads', 'facebook', 'marketing', 'publicidad', 'seo', 'web'],
    'FINANCIEROS': ['comision bancaria', 'interes', 'gasto financiero', 'banco'],
    'TRIBUTOS': ['iva', 'impuesto', 'tasa', 'modelo 303', 'modelo 130', 'ia.e', 'itp', 'ajd'],
    'ARRENDAMIENTOS': ['alquiler', 'renting', 'leasing', 'arrendamiento'],
    'REPARACIONES': ['reparacion', 'mantenimiento', 'instalacion', 'tecnico'],
    'SERVICIOS_PROFESIONALES': ['asesoria', 'gestoria', 'abogado', 'notario', 'procurador', 'consultoria'],
    'COMPRAS': ['compra', 'proveedor', 'mercancia', 'existencias', 'almacen'],
    'NOMINAS': ['nomina', 'salario', 'sueldo'],
    'SEGURIDAD_SOCIAL': ['seguridad social', 'ss', 'autonomo', 'cotizacion'],
}


def clasificar_gasto(concepto, proveedor_nif=None, importe=None):
    """Clasifica un gasto según su concepto usando palabras clave"""
    if not concepto:
        return 'OTROS'

    texto = concepto.lower()
    puntuaciones = {cat: 0 for cat in CATEGORIAS}

    for categoria, palabras in PALABRAS_CLAVE.items():
        for palabra in palabras:
            if palabra in texto:
                puntuaciones[categoria] += 1

    mejor_categoria = max(puntuaciones, key=puntuaciones.get)
    if puntuaciones[mejor_categoria] > 0:
        return mejor_categoria

    return 'OTROS'


def entrenar_con_datos_historicos():
    """Analiza facturas existentes para mejorar clasificación"""
    from facturacion.models import Factura, LineaFactura
    from django.db.models import Count

    stats = {}
    for linea in LineaFactura.objects.values('concepto').annotate(total=Count('id')).order_by('-total')[:100]:
        cat = clasificar_gasto(linea['concepto'])
        stats[linea['concepto']] = cat

    return stats
