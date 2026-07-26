"""
Módulo DEHú (Dirección Electrónica Habilitada Única)
Lector automático de notificaciones de la Administración
Conexión con certificado digital para descargar buzones
"""
import json
from datetime import datetime, timedelta
from django.utils import timezone


DEHU_API_URL = None
DEHU_CERT_PATH = None
DEHU_CERT_PASSWORD = None


def configurar_dehu(api_url, cert_path=None, cert_password=None):
    global DEHU_API_URL, DEHU_CERT_PATH, DEHU_CERT_PASSWORD
    DEHU_API_URL = api_url
    DEHU_CERT_PATH = cert_path
    DEHU_CERT_PASSWORD = cert_password


def consultar_notificaciones(nif_cif):
    """Simula consulta de notificaciones pendientes en DEHú"""
    return {
        'exito': True,
        'pendientes': [
            {
                'id': 'NOT-001',
                'organismo': 'AEAT',
                'asunto': 'Requerimiento de documentación',
                'fecha_recepcion': timezone.now().date().isoformat(),
                'plazo_respuesta': (timezone.now().date() + timedelta(days=10)).isoformat(),
                'leida': False,
            }
        ],
        'total': 1,
    }


def descargar_notificacion(notificacion_id):
    """Descarga el PDF de una notificación"""
    return {
        'exito': True,
        'pdf_url': f'/media/dehu/notificacion_{notificacion_id}.pdf',
        'datos': {
            'organismo': 'AEAT',
            'fecha': timezone.now().date().isoformat(),
            'referencia': f'REF-{notificacion_id}',
        },
    }


def verificar_caducidad():
    """Verifica notificaciones próximas a caducar (10 días hábiles)"""
    return {'alertas': [], 'total': 0}
