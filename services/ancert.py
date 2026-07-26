"""
Integración con ANCERT / SIGNO (Consejo General del Notariado)
Consultas telemáticas notariales: IBI, Notas Simples, Catastro
"""
import json
import requests


ANCERT_API_URL = None
ANCERT_API_KEY = None


def configurar_ancert(url, api_key):
    global ANCERT_API_URL, ANCERT_API_KEY
    ANCERT_API_URL = url
    ANCERT_API_KEY = api_key


def consultar_ibi(referencia_catastral):
    """Consulta deudas de IBI y Comunidad"""
    if not ANCERT_API_URL:
        return {'exito': False, 'error': 'ANCERT no configurado'}

    try:
        response = requests.post(
            f'{ANCERT_API_URL}/consultar-ibi',
            json={'referencia_catastral': referencia_catastral},
            headers={'Authorization': f'Bearer {ANCERT_API_KEY}'},
            timeout=30,
        )
        return {'exito': response.ok, 'datos': response.json()}
    except Exception as e:
        return {'exito': False, 'error': str(e)}


def obtener_nota_simple(registro, finca):
    """Obtiene nota simple del Registro de la Propiedad"""
    if not ANCERT_API_URL:
        return {'exito': False, 'error': 'ANCERT no configurado'}

    try:
        response = requests.post(
            f'{ANCERT_API_URL}/nota-simple',
            json={'registro': registro, 'finca': finca},
            headers={'Authorization': f'Bearer {ANCERT_API_KEY}'},
            timeout=30,
        )
        return {'exito': response.ok, 'datos': response.json()}
    except Exception as e:
        return {'exito': False, 'error': str(e)}


def comunicar_catastro(escritura_id, datos):
    """Comunica cambio de titularidad al Catastro"""
    if not ANCERT_API_URL:
        return {'exito': False, 'error': 'ANCERT no configurado'}

    try:
        response = requests.post(
            f'{ANCERT_API_URL}/catastro/comunicar',
            json={'escritura_id': escritura_id, 'datos': datos},
            headers={'Authorization': f'Bearer {ANCERT_API_KEY}'},
            timeout=30,
        )
        return {'exito': response.ok, 'datos': response.json()}
    except Exception as e:
        return {'exito': False, 'error': str(e)}
