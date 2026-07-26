import io, csv, json
from datetime import datetime, date
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.apps import apps
from django.db.models import FileField, ImageField, AutoField, ForeignKey, ManyToManyField

IMPORTABLE_MODELS = {}

def _get_importable_models():
    if IMPORTABLE_MODELS:
        return IMPORTABLE_MODELS
    for app_config in apps.get_app_configs():
        if app_config.label in ('common', 'sessions', 'admin', 'contenttypes', 'auth', 'messages', 'staticfiles', 'otp_static', 'otp_totp', 'two_factor', 'crispy_forms', 'crispy_bootstrap5', 'rest_framework', 'corsheaders', 'django_otp'):
            continue
        for model in app_config.get_models():
            name = f'{app_config.label}.{model.__name__}'
            if model.__name__ in ('User', 'Permission', 'Group', 'ContentType', 'LogEntry', 'Session', 'MetricasAlmacenadas'):
                continue
            IMPORTABLE_MODELS[name] = {
                'model': model,
                'app_label': app_config.verbose_name or app_config.label,
                'model_name': model._meta.verbose_name_plural or model.__name__,
                'fields': [
                    f for f in model._meta.concrete_fields
                    if not isinstance(f, (AutoField, FileField, ImageField, ForeignKey))
                    and not getattr(f, 'auto_now_add', False)
                    and not getattr(f, 'auto_now', False)
                ]
            }
    return IMPORTABLE_MODELS


@staff_member_required
def importar_seleccionar(request):
    models = _get_importable_models()
    ctx = {
        'models': [{'key': k, 'name': f'{v["app_label"]} - {v["model_name"]}'} for k, v in sorted(models.items())]
    }
    return render(request, 'core/importar_seleccionar.html', ctx)


@staff_member_required
def importar_subir(request, model_key):
    models = _get_importable_models()
    info = models.get(model_key)
    if not info:
        messages.error(request, 'Modelo no encontrado')
        return redirect('importar_seleccionar')

    if request.method == 'POST' and request.FILES.get('archivo'):
        archivo = request.FILES['archivo']
        try:
            raw_data = _leer_archivo(archivo)
        except Exception as e:
            messages.error(request, f'Error al leer archivo: {e}')
            return render(request, 'core/importar_columnas.html', {'model_key': model_key, 'model_info': info, 'columns': [], 'preview': []})

        if not raw_data:
            messages.error(request, 'El archivo está vacío')
            return render(request, 'core/importar_columnas.html', {'model_key': model_key, 'model_info': info, 'columns': [], 'preview': []})

        columns = list(raw_data[0].keys()) if raw_data[0] else []
        preview = raw_data[:5]
        session_data = json.dumps(raw_data[:200], default=str)
        request.session['import_preview'] = session_data
        request.session['import_columns'] = columns
        request.session['import_model_key'] = model_key

        model_fields = info['fields']
        field_map = _auto_map(columns, model_fields)

        return render(request, 'core/importar_columnas.html', {
            'model_key': model_key,
            'model_info': info,
            'columns': columns,
            'preview': preview,
            'field_map': field_map,
            'model_fields': [(f.name, f.verbose_name or f.name) for f in model_fields],
        })

    return render(request, 'core/importar_columnas.html', {
        'model_key': model_key,
        'model_info': info,
        'columns': [],
        'preview': [],
    })


@staff_member_required
def importar_ejecutar(request):
    if request.method != 'POST':
        return redirect('importar_seleccionar')

    model_key = request.session.get('import_model_key')
    raw_json = request.session.get('import_preview')
    mapping = {}
    for k, v in request.POST.items():
        if k.startswith('map_'):
            field = k[4:]
            if v and v != '__ignorar__':
                mapping[field] = v

    if not model_key or not raw_json:
        messages.error(request, 'Sesión expirada, vuelve a subir el archivo')
        return redirect('importar_seleccionar')

    models = _get_importable_models()
    info = models.get(model_key)
    if not info:
        messages.error(request, 'Modelo no encontrado')
        return redirect('importar_seleccionar')

    model = info['model']
    rows = json.loads(raw_json)
    creados = 0
    errores = []

    for idx, row in enumerate(rows, 1):
        try:
            kwargs = {}
            for col_origen, field_name in mapping.items():
                if col_origen in row:
                    valor = row[col_origen]
                    if valor == '' or valor is None:
                        continue
                    kwargs[field_name] = valor

            if kwargs:
                model.objects.create(**kwargs)
                creados += 1
        except Exception as e:
            errores.append(f'Fila {idx}: {e}')

    del request.session['import_preview']
    del request.session['import_columns']
    del request.session['import_model_key']

    if creados:
        messages.success(request, f'Importados {creados} registros correctamente.')
    if errores:
        messages.warning(request, f'{len(errores)} errores: ' + '; '.join(errores[:5]))

    return redirect('importar_seleccionar')


def _leer_archivo(archivo):
    ext = archivo.name.split('.')[-1].lower()
    contenido = archivo.read()

    if ext == 'csv':
        return _leer_csv(contenido)
    elif ext in ('xls', 'xlsx'):
        return _leer_excel(contenido)
    else:
        raise ValueError('Formato no soportado. Usa CSV o Excel (.xlsx)')


def _leer_csv(contenido):
    text = contenido.decode('utf-8-sig')
    reader = csv.DictReader(io.StringIO(text))
    return [row for row in reader]


def _leer_excel(contenido):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(contenido), read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h).strip() if h else f'Columna_{i}' for i, h in enumerate(rows[0])]
    result = []
    for row in rows[1:]:
        row_data = {}
        for i, val in enumerate(row):
            if i < len(headers):
                row_data[headers[i]] = _serializar(val)
        if any(v for v in row_data.values()):
            result.append(row_data)
    return result


def _serializar(val):
    if val is None:
        return ''
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, Decimal):
        return float(val)
    return str(val).strip()


def _auto_map(columns, model_fields):
    field_map = {}
    field_names = {f.name: f for f in model_fields}
    field_verbose = {f.verbose_name.lower() if f.verbose_name else '': f for f in model_fields}

    for col in columns:
        col_lower = col.lower().replace(' ', '_').replace('-', '_')
        mapped = None

        if col_lower in field_names:
            mapped = col_lower
        else:
            for vname, field in field_verbose.items():
                if col_lower in vname or vname in col_lower:
                    mapped = field.name
                    break

            if not mapped:
                for fname, field in field_names.items():
                    if col_lower in fname or fname in col_lower:
                        mapped = fname
                        break

        if mapped:
            field_map[col] = mapped
        else:
            field_map[col] = '__ignorar__'

    return field_map
