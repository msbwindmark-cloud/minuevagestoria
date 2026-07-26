#!/usr/bin/env python
"""
Seeder completo para Minotaria.
Puebla la BD con ejemplos realistas de todos los modelos.
Uso: python seed/seed_all.py [--force]
      --force: borra datos existentes antes de insertar
"""
import os
import sys
import json
from datetime import date, datetime, timedelta
from decimal import Decimal
from random import randint, choice, uniform

# Ajustar path del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gestoria_core.settings')

import django
django.setup()

from django.utils import timezone
from django.db import transaction
from django.conf import settings
from django.contrib.auth.hashers import make_password

# ‚  ‚  ‚   Imports de modelos ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  
from users.models import User
from common.models import AuditLog
from clientes.models import Cliente, CertificadoDigital, NotaRapida
from expedientes.models import (Expediente, HistorialExpediente,
    PlantillaChecklist, ChecklistTarea, TimeEntry, VistaGuardada, ValidadorModelo)
from documentos.models import Documento
from facturacion.models import (Factura, LineaFactura, Impuesto,
    CobroRecurrente, RemesaSEPA, PagoEnLinea, ExportacionContable)
from calendario_fiscal.models import Vencimiento, AlertaFiscal
from notaria.models import (Protocolo, Escritura, Otorgante, MedioPago,
    Copia, LibroIndicador, Poliza, ArancelCalculo, ExpedienteJurisdiccion)
from presupuestos.models import Presupuesto, LineaPresupuesto, PlantillaPresupuesto
from comunicaciones.models import PlantillaComunicacion, HistorialComunicacion, CampaniaComunicacion
from laboral.models import Trabajador, Nomina, ContratoLaboral, BajaMedica, ParteAccidente
from contabilidad.models import EjercicioContable, ExtractoBancario, MovimientoConciliado, LibroRegistro
from portal_cliente.models import PortalClienteConfig, MensajePortal, DocumentoSubidoCliente
from dashboard.models import PanelConfig, Indicador, MetricasAlmacenadas
from firma.models import SolicitudFirma, DocumentoFirmado, AutorizacionRepresentacion
from automatizaciones.models import WebhookEndpoint, TareaRPA, LogAutomatizacion
from rgpd.models import Consentimiento, HojaEncargo, SolicitudEjercicioDerecho
from trafico.models import Vehiculo, TramiteDGT, Multa
from envios.models import EnvioCertificado
from archivo_fisico.models import UbicacionArchivo, DocumentoFisico, PrestamoDocumento
from agenda_notarial.models import SalaFirma, CitaFirma
from transparencia_hipotecaria.models import ActaTransparencia

# ‚  ‚  ‚   Helpers ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

def _rand_date(start=date(2024, 1, 1), end=date(2026, 12, 31)):
    return start + timedelta(days=randint(0, (end - start).days))

def _rand_decimal(lo=100, hi=10000, places=2):
    return Decimal(str(round(uniform(lo, hi), places)))

def _rand_choice(opts):
    return choice(list(opts))

def _make_json(**kw):
    return json.dumps(kw, ensure_ascii=False, default=str)

class Seeder:
    """Puebla la BD con datos de ejemplo."""

    def __init__(self, force=False):
        self.force = force
        self.verbosidad = True

        # Almacenes para reusar objetos
        self.admin = None
        self.gestores = []
        self.notarios = []
        self.oficiales = []
        self.clientes_particulares = []
        self.clientes_autonomos = []
        self.clientes_pymes = []
        self.expedientes = []
        self.facturas = []
        self.protocolos = []
        self.escrituras = []
        self.salas = []
        self.ubicaciones = []
        self.vehiculos = []
        self.trabajadores = []

    def log(self, msg):
        if self.verbosidad:
            print(f'  [+] {msg}')

    # ‚  ‚  ‚   Limpieza ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _limpiar(self):
        if not self.force:
            return
        print('  [!] Limpiando datos existentes...')
        tablas = [
            AuditLog, PrestamoDocumento, DocumentoFisico, UbicacionArchivo,
            CitaFirma, SalaFirma, ActaTransparencia, EnvioCertificado,
            Multa, TramiteDGT, Vehiculo, LogAutomatizacion, TareaRPA,
            WebhookEndpoint, DocumentoFirmado, SolicitudFirma,
            AutorizacionRepresentacion, HojaEncargo, Consentimiento,
            SolicitudEjercicioDerecho, CampaniaComunicacion, HistorialComunicacion,
            PlantillaComunicacion, MovimientoConciliado, ExtractoBancario,
            LibroRegistro, EjercicioContable,
            Nomina, ContratoLaboral, BajaMedica, ParteAccidente,
            Trabajador, ExportacionContable, PagoEnLinea, RemesaSEPA,
            CobroRecurrente, LineaFactura, Factura, Impuesto,
            LineaPresupuesto, Presupuesto, PlantillaPresupuesto,
            MensajePortal, DocumentoSubidoCliente, PortalClienteConfig,
            Documento, ValidadorModelo, VistaGuardada, TimeEntry,
            ChecklistTarea, PlantillaChecklist, HistorialExpediente, Expediente,
            NotaRapida, CertificadoDigital, Cliente,
            ArancelCalculo, Copia, MedioPago, Otorgante, Escritura,
            Protocolo, ExpedienteJurisdiccion, Poliza, LibroIndicador,
            Vencimiento, AlertaFiscal, PanelConfig, Indicador, MetricasAlmacenadas,
        ]
        for m in tablas:
            m.objects.all().delete()
        # No borrar admin ni superuser
        User.objects.filter(is_superuser=False).delete()
        print('  [+] Datos limpiados.\n')

    # ‚  ‚  ‚   Usuarios ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_usuarios(self):
        # Admin (ya existe, buscarlo o crearlo)
        self.admin, created = User.objects.get_or_create(
            email='admin@minotaria.com',
            defaults={
                'username': 'admin',
                'password': make_password('admin'),
                'is_superuser': True,
                'is_staff': True,
                'is_gestor': True,
                'first_name': 'Admin',
                'last_name': 'Minotaria',
            }
        )
        if created:
            self.log('Admin creado: admin@minotaria.com / admin')

        gestores_data = [
            ('ana.garcia@minotaria.com', 'Ana', 'Garc√ a L√ pez'),
            ('carlos.ruiz@minotaria.com', 'Carlos', 'Ruiz Mart√ nez'),
        ]
        for email, fn, ln in gestores_data:
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email.split('@')[0],
                    'password': make_password('gestor123'),
                    'is_staff': True,
                    'is_gestor': True,
                    'first_name': fn,
                    'last_name': ln,
                }
            )
            self.gestores.append(u)
        self.log(f'{len(self.gestores)} gestores creados')

        notarios_data = [
            ('javier.sanz@notaria.com', 'Javier', 'Sanz P√ rez'),
            ('maria.lopez@notaria.com', 'Mar√ a', 'L√ pez D√ az'),
        ]
        for email, fn, ln in notarios_data:
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email.split('@')[0],
                    'password': make_password('notario123'),
                    'is_staff': True,
                    'is_notario': True,
                    'first_name': fn,
                    'last_name': ln,
                }
            )
            self.notarios.append(u)
        self.log(f'{len(self.notarios)} notarios creados')

        oficiales_data = [
            ('laura.martin@notaria.com', 'Laura', 'Mart√ n Ruiz'),
        ]
        for email, fn, ln in oficiales_data:
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email.split('@')[0],
                    'password': make_password('oficial123'),
                    'is_staff': True,
                    'is_oficial': True,
                    'first_name': fn,
                    'last_name': ln,
                }
            )
            self.oficiales.append(u)
        self.log(f'{len(self.oficiales)} oficiales creados')

    # ‚  ‚  ‚   Clientes ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_clientes(self):
        data = [
            # (nombre, nif, tipo, email, telefono, direccion, iban, tags)
            ('Carlos Mart√ nez G√ mez', '12345678A', 'PARTICULAR', 'carlos.martinez@gmail.com',
             '612345678', 'Calle Mayor 12, 28001 Madrid', 'ES9121000418450200051332', 'herencia,compraventa'),
            ('Mar√ a Fern√ ndez Ruiz', '87654321B', 'PARTICULAR', 'maria.fernandez@yahoo.es',
             '698765432', 'Av. de la Constituci√ n 45, 41001 Sevilla', 'ES3020901320500034567890', 'renta'),
            ('Construcciones L√ pez SL', 'B12345678', 'PYME', 'info@construccioneslopez.es',
             '934567890', 'Pol. Ind. 22, Nave 6, 08001 Barcelona', 'ES7620714356007845776543', 'iva,trimestral'),
            ('TechSolutions 2020 SL', 'B87654321', 'PYME', 'admin@techsolutions.es',
             '915557778', 'C/ Serrano 100, 28006 Madrid', 'ES4404876500134267890123', 'sociedades'),
            ('Antonio S√ nchez P√ rez', '11223344D', 'AUTONOMO', 'antonio.sanchez@outlook.com',
             '654321987', 'Plaza Nueva 3, 18001 Granada', 'ES6621000418450200051332', 'autonomo,iva'),
            ('Laura Garc√ a Navarro', '44332211E', 'AUTONOMO', 'laura.garcia@gmail.com',
             '677889900', 'C/ San Miguel 22, 46001 Valencia', 'ES3100418450200051332765', 'renta,autonomo'),
            ('Inversiones Inmobiliarias del Sur SL', 'B11223344', 'PYME', 'info@inmobiliariasur.es',
             '955556677', 'Av. de Andaluc√ a 50, 29001 M√ laga', 'ES5520714356007845776543', 'compraventa,herencia'),
            ('Pedro Jim√ nez Torres', '55667788F', 'PARTICULAR', 'pedro.jimenez@hotmail.com',
             '611223344', 'C/ Real 8, 50001 Zaragoza', 'ES7721000418450200051332', 'herencia'),
        ]
        for nombre, nif, tipo, email, telefono, direccion, iban, tags in data:
            c = Cliente.objects.create(
                nombre_razon_social=nombre,
                nif_cif=nif,
                tipo=tipo,
                email=email,
                telefono=telefono,
                direccion=direccion,
                iban=iban,
                tags=tags,
                is_active=True,
                acepto_rgpd=True,
                fecha_aceptacion_rgpd=timezone.now() - timedelta(days=randint(30, 365)),
                notificar_email=True,
                notificar_whatsapp=choice([True, False]),
                created_by=self.admin,
            )
            if tipo == 'PARTICULAR':
                self.clientes_particulares.append(c)
            elif tipo == 'AUTONOMO':
                self.clientes_autonomos.append(c)
            else:
                self.clientes_pymes.append(c)

        self.log(f'{len(self.clientes_particulares)} particulares, '
                 f'{len(self.clientes_autonomos)} aut√ nomos, '
                 f'{len(self.clientes_pymes)} pymes')

        # Certificados digitales
        for c in self.clientes_pymes + self.clientes_autonomos[:2]:
            CertificadoDigital.objects.create(
                cliente=c,
                password='cifrado_aqui',
                fecha_expiracion=_rand_date(date(2026, 6, 1), date(2028, 12, 31)),
                emitido_por='FNMT-RCM',
                serie=f'{randint(100000,999999):06X}',
                activo=True,
            )
        self.log('Certificados digitales creados')

        # Notas r√ pidas
        for cli in self.clientes_particulares[:3]:
            NotaRapida.objects.create(
                cliente=cli,
                usuario=choice(self.gestores),
                tipo=_rand_choice(['LLAMADA', 'EMAIL', 'WHATSAPP', 'VISITA']),
                contenido=f'Contacto con {cli.nombre_razon_social} para seguimiento de expediente.',
                tarea_pendiente=choice([True, False]),
            )
        self.log('Notas r√ pidas creadas')

    # ‚  ‚  ‚   Presupuestos ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_presupuestos(self):
        plantillas = [
            PlantillaPresupuesto.objects.create(nombre='Herencia b√ sica', activo=True,
                lineas_defecto=json.dumps([
                    {'descripcion': 'Tramitaci√ n herencia simple', 'cantidad': 1, 'precio': 500},
                    {'descripcion': 'Liquidaci√ n ISD', 'cantidad': 1, 'precio': 200},
                ])),
            PlantillaPresupuesto.objects.create(nombre='Cambio titularidad veh√ culo', activo=True,
                lineas_defecto=json.dumps([
                    {'descripcion': 'Tramitaci√ n transferencia DGT', 'cantidad': 1, 'precio': 150},
                    {'descripcion': 'Tasas DGT', 'cantidad': 1, 'precio': 50},
                ])),
            PlantillaPresupuesto.objects.create(nombre='Declaraci√ n Renta', activo=True,
                lineas_defecto=json.dumps([
                    {'descripcion': 'Declaraci√ n IRPF', 'cantidad': 1, 'precio': 80},
                ])),
        ]
        self.log(f'{len(plantillas)} plantillas de presupuesto')

        estados_presup = ['BORRADOR', 'ENVIADO', 'ACEPTADO', 'CONVERTIDO']
        for i, cli in enumerate(self.clientes_particulares[:4] + self.clientes_autonomos[:2]):
            base = _rand_decimal(200, 2000)
            iva_pct = Decimal('21')
            total = (base * (1 + iva_pct / 100)).quantize(Decimal('0.01'))
            p = Presupuesto.objects.create(
                numero=f'PRE-{2025}-{i+1:04d}',
                cliente=cli,
                asunto=f'Presupuesto {cli.nombre_razon_social} - {choice(["Herencia", "Renta", "Asesor√ a", "Tr√ mite"])}',
                estado=_rand_choice(estados_presup),
                base_imponible=base,
                iva=iva_pct,
                total=total,
                fecha_validez=_rand_date(date(2025, 1, 1), date(2025, 12, 31)),
                created_by=self.admin,
            )
            LineaPresupuesto.objects.create(presupuesto=p,
                descripcion='Honorarios profesionales', cantidad=1,
                precio_unitario=base, importe=base)
            self.log(f'Presupuesto: {p.numero} - {cli} ({total}‚  )')

    # ‚  ‚  ‚   Expedientes ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_expedientes(self):
        # Plantillas checklist
        pt1 = PlantillaChecklist.objects.create(nombre='Cierre 1er Trimestre',
            tareas='Facturas emitidas revisadas\nFacturas recibidas subidas\nCuadrado IVA\nModelo 303 presentado')
        pt2 = PlantillaChecklist.objects.create(nombre='Cierre Anual 2025',
            tareas='Resumen anual\nModelo 390\nLibros registro')
        self.log('Checklist plantillas creadas')

        tipos_tramite = ['ALTA_AUTONOMO', 'TRANSFERENCIA_VEHICULO', 'RENTA',
                         'IVA', 'SOCIAL', 'LABORAL', 'HERENCIA', 'COMPRAVENTA']
        estados = ['PENDIENTE_DOC', 'DOC_RECIBIDA', 'EN_PROCESO', 'PRESENTADO', 'FINALIZADO', 'CANCELADO']

        all_clientes = self.clientes_particulares + self.clientes_autonomos + self.clientes_pymes
        for i in range(12):
            cli = _rand_choice(all_clientes)
            codigo = f'EXP-{2025}-{i+1:04d}'
            estado = _rand_choice(estados)
            exp = Expediente.objects.create(
                codigo=codigo,
                cliente=cli,
                tipo_tramite=_rand_choice(tipos_tramite),
                estado=estado,
                asignado_a=_rand_choice(self.gestores),
                fecha_limite=_rand_date(date(2025, 3, 1), date(2026, 6, 30)),
                descripcion=f'{cli.nombre_razon_social} - Tr√ mite de {estado}',
                presupuesto=_rand_decimal(100, 3000),
                presupuesto_aceptado=choice([True, False]),
                created_by=self.admin,
            )
            # Historial
            HistorialExpediente.objects.create(
                expediente=exp, usuario=self.admin,
                estado_anterior='PENDIENTE_DOC', estado_nuevo=estado,
                nota='Expediente creado autom√ ticamente')
            # Checklist tareas
            for pt in [pt1, pt2]:
                for tarea in pt.tareas.split('\n'):
                    if tarea.strip():
                        ChecklistTarea.objects.create(
                            cliente=cli, plantilla=pt, periodo='T1 2026',
                            tarea=tarea.strip(), completado=choice([True, False]),
                            completado_por=choice(self.gestores) if choice([True, False]) else None,
                        )
            # Time entries
            for _ in range(randint(0, 3)):
                mins = randint(15, 120)
                inicio = timezone.now() - timedelta(days=randint(0, 60), hours=randint(0, 8))
                TimeEntry.objects.create(
                    expediente=exp, cliente=cli,
                    usuario=_rand_choice(self.gestores),
                    descripcion=f'Trabajo en {codigo}',
                    fecha_inicio=inicio,
                    duracion_minutos=mins,
                    facturable=choice([True, False]),
                    tarifa_hora=Decimal('50'),
                )
            self.expedientes.append(exp)

        self.log(f'{len(self.expedientes)} expedientes creados')

        # Vistas guardadas
        for g in self.gestores:
            VistaGuardada.objects.create(
                usuario=g, nombre=f'Mis expedientes {g.first_name}',
                filtros=json.dumps({'asignado_a': g.id}))
        self.log('Vistas guardadas creadas')

        # Validaciones
        for cli in self.clientes_autonomos[:2]:
            ValidadorModelo.objects.create(
                cliente=cli, modelo='303', periodo='1T 2026',
                resultado=json.dumps({'errores': [], 'advertencias': ['Revisar cuota']}),
                errores=0, advertencias=1, valido=True)
        self.log('Validaciones de modelos creadas')

    # ‚  ‚  ‚   Documentos ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_documentos(self):
        tipos_doc = ['DNI', 'ESCRITURA', 'CONTRATO', 'MODELO303', 'FACTURA', 'OTRO']
        for exp in self.expedientes[:6]:
            Documento.objects.create(
                cliente=exp.cliente, expediente=exp,
                tipo=_rand_choice(tipos_doc),
                descripcion=f'Documento de {exp.codigo}',
                visible_cliente=choice([True, False]),
                created_by=self.admin,
            )
        self.log('Documentos creados')

    # ‚  ‚  ‚   Facturaci√ n ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_facturacion(self):
        # Impuestos
        Impuesto.objects.create(nombre='IVA General', tipo='IVA', porcentaje=Decimal('21.00'), activo=True)
        Impuesto.objects.create(nombre='IVA Reducido', tipo='IVA', porcentaje=Decimal('10.00'), activo=True)
        Impuesto.objects.create(nombre='IRPF Retenci√ n', tipo='IRPF', porcentaje=Decimal('15.00'), activo=True)
        self.log('Impuestos creados')

        estados_fact = ['PENDIENTE', 'PAGADA', 'VENCIDA']
        all_clientes = self.clientes_particulares + self.clientes_autonomos + self.clientes_pymes
        for i in range(10):
            cli = _rand_choice(all_clientes)
            base = _rand_decimal(300, 5000)
            iva_pct = Decimal('21.00')
            total = (base * (1 + iva_pct / 100)).quantize(Decimal('0.01'))
            f = Factura.objects.create(
                numero=f'F-{2025}-{i+1:04d}',
                cliente=cli,
                tipo='EMITIDA',
                fecha_emision=_rand_date(date(2025, 1, 1), date(2026, 3, 31)),
                fecha_vencimiento=_rand_date(date(2025, 2, 1), date(2026, 6, 30)),
                base_imponible=base, iva=iva_pct,
                total=total,
                estado=_rand_choice(estados_fact),
                metodo_pago=_rand_choice(['TRANSFERENCIA', 'TARJETA', 'SEPA', 'BIZUM']),
                notas=f'Factura para {cli.nombre_razon_social}',
                created_by=self.admin,
            )
            LineaFactura.objects.create(factura=f,
                descripcion='Honorarios profesionales', cantidad=1,
                precio_unitario=base, importe=base)
            self.facturas.append(f)

        self.log(f'{len(self.facturas)} facturas creadas')

        # Cobros recurrentes
        for cli in self.clientes_autonomos + self.clientes_pymes[:2]:
            CobroRecurrente.objects.create(
                cliente=cli, concepto='Cuota asesor√ a mensual',
                importe=_rand_decimal(50, 300), periodo='MENSUAL',
                dia_cobro=1, proximo_cobro=date(2026, 8, 1),
                activo=True, created_by=self.admin,
            )
        self.log('Cobros recurrentes creados')

        # Pagos en l√ nea
        for f in self.facturas[:3]:
            PagoEnLinea.objects.create(
                factura=f, cliente=f.cliente, importe=f.total,
                estado=_rand_choice(['PENDIENTE', 'PAGADO']),
                enlace_unico=f'enlace-pago-{f.id}',
                metodo_pago='TARJETA',
            )
        self.log('Pagos en l√ nea creados')

        # Exportaciones contables
        for i, cli in enumerate(self.clientes_pymes[:2]):
            ExportacionContable.objects.create(
                cliente=cli, software=_rand_choice(['A3', 'SAGE', 'CONTAPLUS']),
                periodo='T1 2026', num_asientos=randint(5, 30),
                formato='CSV', created_by=self.admin,
            )
        self.log('Exportaciones contables creadas')

    # ‚  ‚  ‚   Calendario Fiscal ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_calendario_fiscal(self):
        for cli in self.clientes_autonomos + self.clientes_pymes:
            Vencimiento.objects.create(
                nombre=f'Modelo 130 - {choice(["1T", "2T", "3T", "4T"])} 2026',
                cliente=cli, fecha_limite=_rand_date(date(2026, 4, 1), date(2026, 12, 31)),
                estado=_rand_choice(['PENDIENTE', 'PRESENTADO', 'PAGADO']),
                importe=_rand_decimal(200, 5000),
                modelo_oficial='130',
                created_by=self.admin,
            )
            Vencimiento.objects.create(
                nombre=f'Modelo 303 - {choice(["1T", "2T", "3T", "4T"])} 2026',
                cliente=cli, fecha_limite=_rand_date(date(2026, 4, 1), date(2026, 12, 31)),
                estado=_rand_choice(['PENDIENTE', 'PRESENTADO', 'PAGADO']),
                importe=_rand_decimal(500, 10000),
                modelo_oficial='303',
                created_by=self.admin,
            )

        for cli in self.clientes_particulares[:3]:
            Vencimiento.objects.create(
                nombre='Declaraci√ n Renta 2025',
                cliente=cli, fecha_limite=date(2026, 6, 30),
                estado='PENDIENTE', importe=_rand_decimal(0, 3000),
                modelo_oficial='RENTA',
                created_by=self.admin,
            )
        self.log('Vencimientos fiscales creados')

        # Alertas
        for cli in self.clientes_autonomos:
            AlertaFiscal.objects.create(
                cliente=cli, tipo='VENCIMIENTO',
                severidad='MEDIA',
                mensaje=f'Vencimiento pr√ ximo para {cli.nombre_razon_social}',
                leida=choice([True, False]),
                resuelta=choice([True, False]),
            )
        self.log('Alertas fiscales creadas')

    # ‚  ‚  ‚   Notar√ a ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_notaria(self):
        all_clientes = self.clientes_particulares + self.clientes_pymes
        for i in range(8):
            cli = _rand_choice(all_clientes)
            proto = Protocolo.objects.create(
                numero=2025001 + i, a√ o=2025,
                cliente=cli, notario=_rand_choice(self.notarios),
                fecha=_rand_date(date(2025, 1, 1), date(2026, 3, 31)),
                tipo_acto=_rand_choice([
                    'Compraventa', 'Hipoteca', 'Testamento',
                    'Constituci√ n SL', 'Poder', 'Permuta']),
                cuantia=_rand_decimal(10000, 500000),
                created_by=self.admin,
            )
            self.protocolos.append(proto)
        self.log(f'{len(self.protocolos)} protocolos creados')

        for proto in self.protocolos[:5]:
            escritura = Escritura.objects.create(
                protocolo=proto,
                estado=_rand_choice(['BORRADOR', 'LISTO_FIRMA', 'FIRMADO', 'LIQUIDADA']),
                contenido=f'Borrador de escritura para {proto}',
                num_folios=randint(5, 30),
                created_by=self.admin,
            )
            self.escrituras.append(escritura)

            Otorgante.objects.create(
                escritura=escritura, cliente=proto.cliente,
                tipo_compareciente='Comprador',
                verificado=True,
                estado_civil='Casado/a',
            )

            MedioPago.objects.create(
                escritura=escritura, tipo=_rand_choice(['TRANSFERENCIA', 'CHEQUE', 'TARJETA']),
                importe=_rand_decimal(1000, 50000),
                entidad='Banco Ejemplo',
                verificado_lpbc=True,
            )

            Copia.objects.create(
                escritura=escritura, tipo=_rand_choice(['AUTORIZADA', 'SIMPLE']),
                destinatario=proto.cliente.nombre_razon_social,
                asentada_protocolo=choice([True, False]),
            )

            ArancelCalculo.objects.create(
                escritura=escritura,
                tipo_documento=proto.tipo_acto,
                cuantia=proto.cuantia or Decimal('0'),
                num_folios=randint(5, 20),
                num_copias_autorizadas=1, num_copias_simples=1,
                honorarios=_rand_decimal(300, 3000),
                suplidos=_rand_decimal(10, 100),
                iva=_rand_decimal(50, 500),
                total=_rand_decimal(400, 4000),
            )

        self.log(f'{len(self.escrituras)} escrituras con otorgantes, pagos, copias')

        # Libro Indicador
        LibroIndicador.objects.create(
            numero=1, a√ o=2025, tipo='LEGITIMACION',
            cliente=_rand_choice(all_clientes),
            notario=_rand_choice(self.notarios),
            descripcion='Legitimaci√ n de firma para contrato privado',
            arancel=_rand_decimal(30, 100),
        )
        self.log('Libro indicador creado')

        # P√ lizas
        Poliza.objects.create(
            seccion='A', numero_asiento=1, a√ o=2025,
            cliente=_rand_choice(self.clientes_pymes),
            entidad_bancaria='Banco Santander',
            importe=_rand_decimal(50000, 200000),
            fecha_intervencion=_rand_date(date(2025, 6, 1), date(2026, 3, 31)),
            notario=_rand_choice(self.notarios),
            apoderados_validados=True,
        )
        self.log('P√ liza mercantil creada')

        # Expedientes Jurisdicci√ n Voluntaria
        for j in range(3):
            ExpedienteJurisdiccion.objects.create(
                tipo=_rand_choice(['HEREDEROS', 'MATRIMONIO', 'DIVORCIO', 'MONITORIO']),
                numero_expediente=f'EJV-{2025}-{j+1:04d}',
                cliente=_rand_choice(all_clientes),
                notario=_rand_choice(self.notarios),
                estado=_rand_choice(['INICIADO', 'DOCUMENTACION', 'RESUELTO']),
                observaciones=f'Expediente de {_rand_choice(["Declaraci√ n herederos", "Matrimonio", "Divorcio"])}',
            )
        self.log('Expedientes jurisdicci√ n voluntaria creados')

    # ‚  ‚  ‚   Comunicaciones ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_comunicaciones(self):
        plantillas = [
            PlantillaComunicacion.objects.create(nombre='Recordatorio vencimiento',
                canal='EMAIL', asunto='Recordatorio: {{cliente.nombre}} - vencimiento pr√ ximo',
                cuerpo='Estimado/a {{cliente.nombre}}, le recordamos que el pr√ ximo d√ a tiene...'),
            PlantillaComunicacion.objects.create(nombre='Bienvenida nuevo cliente',
                canal='EMAIL', asunto='Bienvenido/a {{cliente.nombre}}',
                cuerpo='Gracias por confiar en nosotros. En breve recibir√ ...'),
            PlantillaComunicacion.objects.create(nombre='Aviso WhatsApp general',
                canal='WHATSAPP', cuerpo='{{cliente.nombre}}, tiene un nuevo documento en su portal.'),
        ]
        self.log(f'{len(plantillas)} plantillas de comunicaci√ n')

        for cli in self.clientes_particulares[:3]:
            HistorialComunicacion.objects.create(
                cliente=cli, canal='EMAIL',
                asunto='Recordatorio fiscal', mensaje='Le recordamos presentar modelo...',
                estado=_rand_choice(['ENVIADO', 'ENTREGADO', 'LEIDO']),
                enviado_por=_rand_choice(self.gestores),
                fecha_envio=timezone.now() - timedelta(days=randint(1, 30)),
                destinatario=cli.email or 'cliente@example.com',
                plantilla_usada=_rand_choice(plantillas),
            )
        self.log('Historial comunicaciones creado')

        CampaniaComunicacion.objects.create(
            nombre='Campa√ a Renta 2025', plantilla=plantillas[0],
            canal='EMAIL', estado='COMPLETADA',
            fecha_envio=timezone.now() - timedelta(days=15),
            enviados=50, exitosos=48, fallidos=2,
            created_by=self.admin,
        )
        self.log('Campa√ a de comunicaci√ n creada')

    # ‚  ‚  ‚   Portal Cliente ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_portal_cliente(self):
        for cli in self.clientes_particulares[:4]:
            PortalClienteConfig.objects.create(
                cliente=cli, activo=True,
                token_acceso=f'token-{cli.id}-{randint(100000,999999)}',
                puede_subir_documentos=True, puede_descargar_documentos=True,
            )
            MensajePortal.objects.create(
                cliente=cli, asunto='Documentaci√ n recibida',
                mensaje=f'Hemos recibido su documentaci√ n correctamente.',
                leido=choice([True, False]),
                remitente_gestoria=True,
            )
        self.log('Portal cliente configurado')

    # ‚  ‚  ‚   Laboral ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_laboral(self):
        for emp in self.clientes_pymes:
            for w in range(randint(2, 4)):
                t = Trabajador.objects.create(
                    cliente_empresa=emp,
                    nombre=f'Trabajador {w+1} de {emp.nombre_razon_social[:15]}',
                    nif=f'{randint(10000000,99999999)}{choice("ABCDEFGH")}',
                    numero_afiliacion=f'{randint(100000000000,999999999999)}',
                    fecha_alta=_rand_date(date(2020, 1, 1), date(2025, 12, 31)),
                    categoria=_rand_choice(['Oficial 1¬ ', 'Administrativo', 'Jefe de obra', 'Auxiliar']),
                    grupo_cotizacion=_rand_choice(['01', '05', '07', '09']),
                    email=f'trabajador{w+1}@{emp.email.split("@")[1] or "empresa.es"}',
                )
                self.trabajadores.append(t)

                Nomina.objects.create(
                    trabajador=t, periodo='Julio 2026',
                    fecha=date(2026, 7, 31),
                    bruto=_rand_decimal(1500, 4000),
                    deducciones=_rand_decimal(200, 800),
                    neto=_rand_decimal(1200, 3200),
                )

                ContratoLaboral.objects.create(
                    trabajador=t, tipo=_rand_choice(['INDEFINIDO', 'TEMPORAL', 'PARCIAL']),
                    fecha_inicio=t.fecha_alta or _rand_date(date(2023, 1, 1), date(2025, 12, 31)),
                    salario_base=_rand_decimal(1200, 2500),
                    activo=choice([True, False]),
                )

                if choice([True, False]):
                    BajaMedica.objects.create(
                        trabajador=t, fecha_inicio=_rand_date(date(2025, 1, 1), date(2026, 6, 30)),
                        tipo=_rand_choice(['IT', 'Maternidad']),
                        activa=choice([True, False]),
                        comunicado_ss=True,
                    )

        self.log(f'{len(self.trabajadores)} trabajadores con n√ minas, contratos y bajas')

    # ‚  ‚  ‚   Contabilidad ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_contabilidad(self):
        ej = EjercicioContable.objects.create(
            a√ o=2026, fecha_inicio=date(2026, 1, 1), fecha_fin=date(2026, 12, 31),
        )
        for cli in self.clientes_pymes:
            ext = ExtractoBancario.objects.create(
                cliente=cli,
                cuenta_bancaria=cli.iban or 'ES0000000000000000000000',
                fecha_inicio=date(2026, 1, 1),
                fecha_fin=date(2026, 3, 31),
                procesado=True, num_movimientos=randint(5, 20),
                saldo_inicial=_rand_decimal(1000, 10000),
                saldo_final=_rand_decimal(2000, 15000),
                created_by=self.admin,
            )
            for _ in range(randint(3, 6)):
                MovimientoConciliado.objects.create(
                    extracto=ext,
                    fecha_operacion=_rand_date(date(2026, 1, 1), date(2026, 3, 31)),
                    concepto=f'Pago {choice(["proveedor", "n√ mina", "seguridad social", "impuesto"])}',
                    importe=_rand_decimal(100, 5000),
                    tipo=_rand_choice(['DEBE', 'HABER']),
                    conciliado=choice([True, False]),
                )

            LibroRegistro.objects.create(
                cliente=cli, tipo='EMITIDAS',
                ejercicio=ej, trimestre=1,
                formato='CSV AEAT',
            )
        self.log('Contabilidad (ejercicios, extractos, movimientos, libros) creada')

    # ‚  ‚  ‚   Firma Electr√ nica ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_firma(self):
        for cli in self.clientes_particulares[:3]:
            doc = Documento.objects.filter(cliente=cli).first()
            if not doc:
                continue
            sol = SolicitudFirma.objects.create(
                cliente=cli, documento=doc,
                metodo=_rand_choice(['OTP', 'EMAIL']),
                estado=_rand_choice(['PENDIENTE', 'ENVIADA', 'FIRMADA']),
                fecha_envio=timezone.now() - timedelta(days=randint(1, 15)),
                created_by=self.admin,
            )
            if sol.estado == 'FIRMADA':
                DocumentoFirmado.objects.create(
                    solicitud=sol, hash_sha256='a' * 64,
                    metadata_firma=json.dumps({'ip': '127.0.0.1', 'user_agent': 'Chrome'}),
                )

        for cli in self.clientes_autonomos[:2]:
            AutorizacionRepresentacion.objects.create(
                cliente=cli, gestoria='Minotaria Gestor√ a SLP',
                representante='Ana Garc√ a L√ pez',
                alcance='Tr√ mites ante AEAT y Seguridad Social',
                fecha_inicio=date(2025, 1, 1),
                firma=True, activa=True,
                created_by=self.admin,
            )
        self.log('Firma electr√ nica y autorizaciones creadas')

    # ‚  ‚  ‚   Automatizaciones ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_automatizaciones(self):
        wh = WebhookEndpoint.objects.create(
            nombre='Notificar Slack', url='https://hooks.slack.com/services/xxx',
            evento='expediente.finalizado', activo=True,
            created_by=self.admin,
        )
        tarea = TareaRPA.objects.create(
            nombre='Descarga AEAT diaria', tipo='DESCARGAR_AEAT',
            estado='ACTIVA', configuracion=json.dumps({'url': 'https://aeat.example.com'}),
            periodicidad='diaria',
            created_by=self.admin,
        )
        LogAutomatizacion.objects.create(
            webhook=wh, resultado='EXITO', mensaje='Webhook enviado correctamente',
            duracion_segundos=randint(1, 10),
        )
        LogAutomatizacion.objects.create(
            tarea_rpa=tarea, resultado='EXITO',
            mensaje='Descarga completada (3 ficheros)',
            duracion_segundos=randint(30, 120),
        )
        self.log('Automatizaciones y logs creados')

    # ‚  ‚  ‚   RGPD ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_rgpd(self):
        for cli in self.clientes_particulares[:3]:
            Consentimiento.objects.create(
                cliente=cli, tipo='HOJA_ENCARGO',
                estado='FIRMADO', fecha_firma=timezone.now() - timedelta(days=randint(30, 365)),
                metodo_firma='EMAIL',
            )
            HojaEncargo.objects.create(
                cliente=cli, numero=f'HE-{2025}-{cli.id:04d}',
                alcance_servicios='Asesor√ a fiscal y laboral completa',
                honorarios=_rand_decimal(500, 3000),
                estado='FIRMADA', vigente=True,
                created_by=self.admin,
            )

        SolicitudEjercicioDerecho.objects.create(
            cliente=_rand_choice(self.clientes_particulares),
            tipo='ACCESO', estado='RESUELTA',
            detalle_solicitud='El cliente solicita acceso a todos sus datos.',
            respuesta='Se ha enviado un PDF con todos los datos.',
        )
        self.log('RGPD (consentimientos, hojas encargo, solicitudes) creado')

    # ‚  ‚  ‚   Tr√ fico DGT ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_trafico(self):
        for cli in self.clientes_particulares[:3] + self.clientes_autonomos[:2]:
            v = Vehiculo.objects.create(
                cliente=cli,
                matricula=f'{randint(1000,9999)}{choice("BCDFGHJKL")}{choice(("A","B","C","D","E","F","G","H"))}',
                marca=_rand_choice(['Seat', 'Renault', 'Peugeot', 'BMW', 'Mercedes', 'Toyota']),
                modelo=_rand_choice(['Le√ n', 'Clio', '308', 'Serie 3', 'Clase C', 'Corolla']),
                bastidor=f'{randint(10000000000000000,99999999999999999)}',
                fecha_matriculacion=_rand_date(date(2015, 1, 1), date(2025, 12, 31)),
                combustible=_rand_choice(['Gasolina', 'Diesel', 'H√ brido', 'El√ ctrico']),
                potencia=randint(90, 250),
                titulares=cli.nombre_razon_social,
            )
            self.vehiculos.append(v)
        self.log(f'{len(self.vehiculos)} veh√ culos creados')

        for v in self.vehiculos[:3]:
            TramiteDGT.objects.create(
                vehiculo=v, cliente=v.cliente,
                tipo=_rand_choice(['TRANSFERENCIA', 'ALTA', 'BAJA', 'DUPLICADO_PERMISO']),
                estado=_rand_choice(['PENDIENTE', 'TRAMITANDO', 'COMPLETADO']),
                tasa=_rand_decimal(50, 200),
                created_by=self.admin,
            )
            Multa.objects.create(
                vehiculo=v, fecha=_rand_date(date(2024, 1, 1), date(2026, 6, 30)),
                organismo=_rand_choice(['DGT', 'Ayuntamiento de Madrid', 'Ayuntamiento de Barcelona']),
                importe=_rand_decimal(50, 500),
                pagada=choice([True, False]),
                recurrida=choice([True, False]),
            )
        self.log('Tr√ mites DGT y multas creados')

    # ‚  ‚  ‚   Env√ os Certificados ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_envios(self):
        for i, cli in enumerate(self.clientes_particulares[:3]):
            EnvioCertificado.objects.create(
                tipo=_rand_choice(['BUROFAX', 'CERTIFICADA', 'NOTIFICACION']),
                cliente=cli, expediente=_rand_choice(self.expedientes) if self.expedientes else None,
                destinatario_nombre='Juzgado de lo Mercantil',
                destinatario_direccion='Plaza del Juez 1, 28001 Madrid',
                asunto='Notificaci√ n judicial',
                contenido='Por la presente se notifica...',
                estado=_rand_choice(['ENVIADO', 'ENTREGADO']),
                codigo_seguimiento=f'{randint(1000000000000,9999999999999)}',
                coste=_rand_decimal(5, 25),
                enviado_por=_rand_choice(self.gestores),
                created_by=self.admin,
            )
        self.log('Env√ os certificados creados')

    # ‚  ‚  ‚   Archivo F√ sico ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_archivo_fisico(self):
        ubi_nombres = ['Estanter√ a A1', 'Estanter√ a A2', 'Caja 01', 'Caja 02', 'Archivo muerto']
        for n in ubi_nombres:
            self.ubicaciones.append(UbicacionArchivo.objects.create(nombre=n, activo=True))
        self.log(f'{len(self.ubicaciones)} ubicaciones de archivo')

        for cli in self.clientes_particulares[:4]:
            df = DocumentoFisico.objects.create(
                cliente=cli, tipo=_rand_choice(['ESCRITURA', 'CONTRATO', 'FACTURA', 'LIBRO', 'OTRO']),
                descripcion=f'Documento original de {cli.nombre_razon_social}',
                ubicacion=_rand_choice(self.ubicaciones),
                prestado=choice([True, False]),
                created_by=self.admin,
            )
            if df.prestado:
                PrestamoDocumento.objects.create(
                    documento=df, usuario=_rand_choice(self.gestores + self.notarios),
                    fecha_devolucion=timezone.now() + timedelta(days=randint(1, 10)),
                    motivo='Revisi√ n',
                )
        self.log('Documentos f√ sicos y pr√ stamos creados')

    # ‚  ‚  ‚   Agenda Notarial ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_agenda_notarial(self):
        salas_nombres = ['Sala Principal', 'Sala 1', 'Sala 2', 'Despacho Notario']
        for n in salas_nombres:
            self.salas.append(SalaFirma.objects.create(nombre=n, capacidad=randint(4, 20), activa=True))
        self.log(f'{len(self.salas)} salas de firma')

        for i, cli in enumerate(self.clientes_particulares[:5]):
            escritura = _rand_choice(self.escrituras) if self.escrituras else None
            CitaFirma.objects.create(
                escritura=escritura, cliente=cli,
                notario=_rand_choice(self.notarios) if self.notarios else None,
                sala=_rand_choice(self.salas),
                fecha_hora=timezone.now() + timedelta(days=randint(1, 60), hours=randint(9, 17)),
                duracion_minutos=30,
                estado=_rand_choice(['PROGRAMADA', 'LECTURA', 'FIRMADA']),
                confirmada=choice([True, False]),
                notas_internas=f'Cita de firma para {cli.nombre_razon_social}',
                created_by=self.admin,
            )
        self.log('Citas de firma notarial creadas')

    # ‚  ‚  ‚   Transparencia Hipotecaria ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_transparencia(self):
        for cli in self.clientes_particulares[:2]:
            ActaTransparencia.objects.create(
                cliente=cli,
                escritura=_rand_choice(self.escrituras) if self.escrituras else None,
                estado=_rand_choice(['PENDIENTE', 'REALIZADO', 'APTO', 'FIRMADO']),
                fecha_acta=timezone.now() - timedelta(days=randint(1, 30)),
                notario=_rand_choice(self.notarios) if self.notarios else None,
                fecha_limite_firma=date(2026, 8, 1),
                respuestas_test=json.dumps({'p1': 'si', 'p2': 'no', 'p3': 'si'}),
                resultado_test='Apto - Riesgo bajo',
                observaciones='Cliente informado de condiciones hipotecarias.',
                created_by=self.admin,
            )
        self.log('Actas de transparencia hipotecaria creadas')

    # ‚  ‚  ‚   Dashboard ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_dashboard(self):
        for g in self.gestores:
            PanelConfig.objects.create(usuario=g, periodo_por_defecto='MES')

        indicadores = [
            Indicador.objects.create(nombre='Clientes activos', tipo='CONTADOR', icono='bi-people'),
            Indicador.objects.create(nombre='Expedientes abiertos', tipo='CONTADOR', icono='bi-folder2'),
            Indicador.objects.create(nombre='Facturaci√ n mensual', tipo='GRAFICO', icono='bi-cash-coin'),
            Indicador.objects.create(nombre='Alertas cr√ ticas', tipo='ALERTA', icono='bi-exclamation-triangle'),
        ]
        self.log(f'{len(indicadores)} indicadores de dashboard')

        MetricasAlmacenadas.objects.create(
            nombre='Facturaci√ n mensual', valor=_rand_decimal(5000, 30000),
            periodo='2026-06', metadata=json.dumps({'fuente': 'facturacion'}),
        )
        self.log('M√ tricas almacenadas creadas')

    # ‚  ‚  ‚   Audit Log ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    def _crear_audit_log(self):
        AuditLog.objects.create(
            user=self.admin, action='LOGIN',
            model_name='auth.user', object_id=str(self.admin.id),
            object_repr=self.admin.email,
            changes='Inicio de sesi√ n desde seed',
            ip_address='127.0.0.1',
        )
        self.log('Registros de auditor√ a creados')

    # ‚  ‚  ‚   Orquestador ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  ‚  

    @transaction.atomic
    def run(self):
        print('\n*** MINOTARIA - Seed Completo ***\n' + '=' * 40)
        self._limpiar()
        self._crear_usuarios()
        self._crear_clientes()
        self._crear_presupuestos()
        self._crear_expedientes()
        self._crear_documentos()
        self._crear_facturacion()
        self._crear_calendario_fiscal()
        self._crear_notaria()
        self._crear_comunicaciones()
        self._crear_portal_cliente()
        self._crear_laboral()
        self._crear_contabilidad()
        self._crear_firma()
        self._crear_automatizaciones()
        self._crear_rgpd()
        self._crear_trafico()
        self._crear_envios()
        self._crear_archivo_fisico()
        self._crear_agenda_notarial()
        self._crear_transparencia()
        self._crear_dashboard()
        self._crear_audit_log()
        print('\n‚    Seed completado. Todos los modelos poblados.\n')
        print('   Usuarios creados:')
        print('     admin@minotaria.com / admin (superuser)')
        print('     ana.garcia@minotaria.com / gestor123')
        print('     carlos.ruiz@minotaria.com / gestor123')
        print('     javier.sanz@notaria.com / notario123')
        print('     maria.lopez@notaria.com / notario123')
        print('     laura.martin@notaria.com / oficial123')
        print()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Poblar BD de Minotaria con datos de ejemplo')
    parser.add_argument('--force', action='store_true', help='Borra datos existentes antes de insertar')
    args = parser.parse_args()

    force = args.force
    if not force:
        respuesta = input('¬ Borrar datos existentes? (s/N): ').strip().lower()
        force = respuesta == 's'

    Seeder(force=force).run()
