from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')

INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'livereload',
    'django.contrib.staticfiles',
    'django_otp',
    'django_otp.plugins.otp_static',
    'django_otp.plugins.otp_totp',
    'two_factor',
    'crispy_forms',
    'crispy_bootstrap5',
    'common',
    'users',
    'core',
    'clientes',
    'expedientes',
    'documentos',
    'facturacion',
    'calendario_fiscal',
    'notaria',
    'portal_cliente',
    'comunicaciones',
    'laboral',
    'contabilidad',
    'dashboard',
    'firma',
    'automatizaciones',
    'rgpd',
    'presupuestos',
    'trafico',
    'envios',
    'archivo_fisico',
    'agenda_notarial',
    'transparencia_hipotecaria',
    'api',
    'rest_framework',
    'corsheaders',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django_otp.middleware.OTPMiddleware',
    'common.middleware.AuditMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

if DEBUG:
    MIDDLEWARE.insert(0, 'livereload.middleware.LiveReloadScript')

ROOT_URLCONF = 'gestoria_core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'gestoria_core.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# PostgreSQL (producción):
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': config('DB_NAME'),
#         'USER': config('DB_USER'),
#         'PASSWORD': config('DB_PASSWORD'),
#         'HOST': config('DB_HOST'),
#         'PORT': config('DB_PORT', default='5432'),
#     }
# }

# SQL Server (producción):
# DATABASES = {
#     'default': {
#         'ENGINE': 'mssql',
#         'NAME': config('DB_NAME'),
#         'USER': config('DB_USER'),
#         'PASSWORD': config('DB_PASSWORD'),
#         'HOST': config('DB_HOST'),
#         'PORT': config('DB_PORT', default='1433'),
#     }
# }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'es-es'
TIME_ZONE = 'Europe/Madrid'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'users.User'
LOGIN_URL = 'two_factor:login'
LOGIN_REDIRECT_URL = 'core:home'
LOGOUT_REDIRECT_URL = 'two_factor:login'

CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

JAZZMIN_SETTINGS = {
    'site_title': 'Minotaria - Gestoría Notarial',
    'site_header': 'Minotaria',
    'site_brand': 'Minotaria',
    'site_logo': None,
    'login_logo': None,
    'login_logo_dark': None,
    'site_logo_classes': 'img-circle',
    'site_icon': None,
    'welcome_sign': 'Bienvenido a Minotaria - Sistema de Gestión Integral',
    'copyright': 'Minotaria © 2026',
    'search_model': ['clientes.Cliente', 'expedientes.Expediente'],
    'user_avatar': None,
    'topmenu_links': [
        {'name': 'Inicio', 'url': 'admin:index', 'permissions': ['auth.view_user']},
        {'model': 'auth.User'},
        {'name': '⬅ Volver a Minotaria', 'url': 'core:home', 'new_window': False, 'icon': 'fas fa-arrow-left', 'permissions': ['auth.view_user']},
    ],
    'usermenu_links': [
        {'name': 'Ver sitio', 'url': 'core:home', 'new_window': True},
    ],
    'show_sidebar': True,
    'navigation_expanded': True,
    'hide_apps': [],
    'hide_models': [],
    'order_with_respect_to': ['users', 'common', 'clientes', 'expedientes', 'documentos', 'facturacion', 'calendario_fiscal', 'trafico', 'notaria', 'presupuestos', 'portal_cliente', 'comunicaciones', 'envios', 'laboral', 'contabilidad', 'firma', 'automatizaciones', 'rgpd', 'archivo_fisico', 'agenda_notarial', 'transparencia_hipotecaria', 'dashboard'],
    'icons': {
        'users.User': 'fas fa-users',
        'clientes.Cliente': 'fas fa-address-card',
        'clientes.CertificadoDigital': 'fas fa-id-card',
        'clientes.NotaRapida': 'fas fa-phone',
        'expedientes.Expediente': 'fas fa-folder-open',
        'expedientes.HistorialExpediente': 'fas fa-history',
        'expedientes.PlantillaChecklist': 'fas fa-clipboard-check',
        'expedientes.ChecklistTarea': 'fas fa-check-double',
        'expedientes.TimeEntry': 'fas fa-clock',
        'documentos.Documento': 'fas fa-file-pdf',
        'facturacion.Factura': 'fas fa-file-invoice-dollar',
        'facturacion.LineaFactura': 'fas fa-list',
        'facturacion.Impuesto': 'fas fa-percent',
        'facturacion.CobroRecurrente': 'fas fa-sync-alt',
        'facturacion.RemesaSEPA': 'fas fa-university',
        'facturacion.PagoEnLinea': 'fas fa-credit-card',
        'calendario_fiscal.Vencimiento': 'fas fa-calendar-alt',
        'calendario_fiscal.AlertaFiscal': 'fas fa-exclamation-triangle',
        'notaria.Protocolo': 'fas fa-book',
        'notaria.Escritura': 'fas fa-file-signature',
        'notaria.Otorgante': 'fas fa-user-tie',
        'notaria.MedioPago': 'fas fa-credit-card',
        'notaria.Copia': 'fas fa-copy',
        'notaria.LibroIndicador': 'fas fa-bookmark',
        'notaria.Poliza': 'fas fa-file-contract',
        'notaria.ArancelCalculo': 'fas fa-calculator',
        'notaria.ExpedienteJurisdiccion': 'fas fa-gavel',
        'presupuestos.Presupuesto': 'fas fa-file-invoice',
        'presupuestos.LineaPresupuesto': 'fas fa-list-ul',
        'presupuestos.PlantillaPresupuesto': 'fas fa-layer-group',
        'portal_cliente.PortalClienteConfig': 'fas fa-user-lock',
        'portal_cliente.MensajePortal': 'fas fa-envelope',
        'portal_cliente.DocumentoSubidoCliente': 'fas fa-upload',
        'comunicaciones.PlantillaComunicacion': 'fas fa-reply-all',
        'comunicaciones.HistorialComunicacion': 'fas fa-comments',
        'comunicaciones.CampaniaComunicacion': 'fas fa-bullhorn',
        'laboral.Trabajador': 'fas fa-user-hard-hat',
        'laboral.Nomina': 'fas fa-file-invoice',
        'laboral.ContratoLaboral': 'fas fa-file-signature',
        'laboral.BajaMedica': 'fas fa-ambulance',
        'laboral.ParteAccidente': 'fas fa-exclamation-circle',
        'contabilidad.EjercicioContable': 'fas fa-calendar',
        'contabilidad.ExtractoBancario': 'fas fa-file-excel',
        'contabilidad.MovimientoConciliado': 'fas fa-exchange-alt',
        'contabilidad.LibroRegistro': 'fas fa-book',
        'firma.SolicitudFirma': 'fas fa-pen-alt',
        'firma.DocumentoFirmado': 'fas fa-file-signature',
        'firma.AutorizacionRepresentacion': 'fas fa-handshake',
        'automatizaciones.WebhookEndpoint': 'fas fa-plug',
        'automatizaciones.TareaRPA': 'fas fa-robot',
        'automatizaciones.LogAutomatizacion': 'fas fa-list-alt',
        'rgpd.Consentimiento': 'fas fa-check-circle',
        'rgpd.HojaEncargo': 'fas fa-file-contract',
        'rgpd.SolicitudEjercicioDerecho': 'fas fa-user-shield',
        'expedientes.VistaGuardada': 'fas fa-eye',
        'expedientes.ValidadorModelo': 'fas fa-check-circle',
        'facturacion.ExportacionContable': 'fas fa-file-export',
        'trafico.Vehiculo': 'fas fa-car',
        'trafico.TramiteDGT': 'fas fa-traffic-light',
        'trafico.Multa': 'fas fa-gavel',
        'envios.EnvioCertificado': 'fas fa-envelope-open-text',
        'archivo_fisico.UbicacionArchivo': 'fas fa-archive',
        'archivo_fisico.DocumentoFisico': 'fas fa-file-alt',
        'archivo_fisico.PrestamoDocumento': 'fas fa-hand-holding',
        'agenda_notarial.SalaFirma': 'fas fa-door-open',
        'agenda_notarial.CitaFirma': 'fas fa-calendar-check',
        'transparencia_hipotecaria.ActaTransparencia': 'fas fa-file-shield',
        'dashboard.PanelConfig': 'fas fa-chart-pie',
        'dashboard.Indicador': 'fas fa-chart-bar',
        'dashboard.MetricasAlmacenadas': 'fas fa-database',
        'common.AuditLog': 'fas fa-clipboard-list',
    },
    'default_icon_parents': 'fas fa-chevron-circle-right',
    'default_icon_children': 'fas fa-circle',
    'related_modal_active': True,
    'custom_css': 'css/admin_fix.css',
    'custom_js': 'js/admin_fix.js',
    'use_google_fonts_cdn': True,
    'show_ui_builder': False,
    'changeform_format': 'horizontal_tabs',
    'changeform_format_overrides': {},
    'language_chooser': False,
}

JAZZMIN_UI_TWEAKS = {
    'navbar_small_text': False,
    'footer_small_text': False,
    'body_small_text': False,
    'brand_small_text': False,
    'brand_colour': 'navbar-warning',
    'accent': 'accent-warning',
    'navbar': 'navbar-white navbar-light',
    'no_navbar_border': False,
    'navbar_fixed': True,
    'layout_boxed': False,
    'footer_fixed': False,
    'sidebar_fixed': True,
    'sidebar': 'sidebar-light-warning',
    'sidebar_nav_small_text': False,
    'sidebar_disable_expand': False,
    'sidebar_nav_child_indent': True,
    'sidebar_nav_compact_style': False,
    'sidebar_nav_legacy_style': False,
    'sidebar_nav_flat_style': False,
    'theme': 'zephyr',
    'default_theme_mode': 'auto',
    'button_classes': {
        'primary': 'btn-warning',
        'secondary': 'btn-secondary',
        'info': 'btn-info',
        'warning': 'btn-warning',
        'danger': 'btn-danger',
        'success': 'btn-success',
    },
}

TWO_FACTOR_PATCH_ADMIN = True
TWO_FACTOR_REMEMBER_COOKIE_AGE = 3600 * 24 * 30
TWO_FACTOR_FORCE_OTP_ADMIN = True

# ─── Celery ──────────────────────────────────────────────────────────────
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Europe/Madrid'
CELERY_BEAT_SCHEDULE = {
    'enviar-recordatorios-vencimientos': {
        'task': 'gestoria_core.tasks.enviar_recordatorios_vencimientos_task',
        'schedule': 3600 * 12,  # cada 12 horas
    },
    'alertar-clientes-sin-actividad': {
        'task': 'gestoria_core.tasks.alertar_clientes_sin_actividad_task',
        'schedule': 3600 * 24,  # cada 24 horas
    },
}

# ─── Django REST Framework ───────────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 50,
    'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'],
}

# ─── CORS ────────────────────────────────────────────────────────────────
CORS_ALLOW_ALL_ORIGINS = DEBUG
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', default='http://localhost:8000').split(',')

# ─── AnyMail ─────────────────────────────────────────────────────────────
ANYMAIL = {
    'MAILGUN_API_KEY': config('MAILGUN_API_KEY', default=''),
    'MAILGUN_SENDER_DOMAIN': config('MAILGUN_SENDER_DOMAIN', default=''),
}
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='Minotaria <noreply@minotaria.es>')

# ─── WeasyPrint ──────────────────────────────────────────────────────────
WEASYPRINT_BASE_URL = BASE_DIR

# ─── Twilio (WhatsApp) ───────────────────────────────────────────────────
TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID', default='')
TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN', default='')
TWILIO_WHATSAPP_NUMBER = config('TWILIO_WHATSAPP_NUMBER', default='')

# ─── Stripe ──────────────────────────────────────────────────────────────
STRIPE_API_KEY = config('STRIPE_API_KEY', default='')
STRIPE_WEBHOOK_SECRET = config('STRIPE_WEBHOOK_SECRET', default='')

# ─── ANCERT ──────────────────────────────────────────────────────────────
ANCERT_API_URL = config('ANCERT_API_URL', default='')
ANCERT_API_KEY = config('ANCERT_API_KEY', default='')
