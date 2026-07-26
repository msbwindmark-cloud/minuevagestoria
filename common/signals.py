from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from django.apps import apps
from .models import AuditLog


IGNORED_APPS = {'common', 'sessions', 'admin', 'contenttypes', 'auth'}
IGNORED_MODELS = {'Permission', 'Group', 'ContentType', 'Session', 'LogEntry', 'Migration', 'AbstractUser', 'User'}

_audit_table_exists = None


def audit_table_exists():
    global _audit_table_exists
    if _audit_table_exists is None:
        try:
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='common_auditlog'"
                )
                _audit_table_exists = cursor.fetchone() is not None
        except Exception:
            _audit_table_exists = False
    return _audit_table_exists


def get_model_name(instance):
    return f'{instance._meta.app_label}.{instance._meta.model_name}'


def get_changes(instance, created=False):
    if created:
        return None
    try:
        old_instance = instance.__class__.objects.get(pk=instance.pk)
        changes = []
        for field in instance._meta.concrete_fields:
            if field.name in {'created_at', 'updated_at', 'last_login', 'date_joined', 'password'}:
                continue
            old_val = getattr(old_instance, field.name)
            new_val = getattr(instance, field.name)
            if old_val != new_val:
                changes.append(f'{field.verbose_name or field.name}: {old_val} -> {new_val}')
        return '\n'.join(changes) if changes else None
    except instance.__class__.DoesNotExist:
        return None


@receiver(post_save)
def audit_model_save(sender, instance, created, **kwargs):
    if not audit_table_exists():
        return
    if sender._meta.app_label in IGNORED_APPS:
        return
    if sender.__name__ in IGNORED_MODELS:
        return
    if hasattr(instance, 'audit_disabled') and getattr(instance, 'audit_disabled', False):
        return
    if sender == AuditLog:
        return

    user = None
    if hasattr(instance, 'created_by') and created:
        user = instance.created_by
    elif hasattr(instance, 'updated_by') and not created:
        user = instance.updated_by

    try:
        AuditLog.objects.create(
            user=user,
            action='CREATE' if created else 'UPDATE',
            model_name=get_model_name(instance),
            object_id=str(instance.pk),
            object_repr=str(instance)[:255],
            changes=get_changes(instance, created),
            timestamp=timezone.now(),
        )
    except Exception:
        pass


@receiver(pre_delete)
def audit_model_delete(sender, instance, **kwargs):
    if not audit_table_exists():
        return
    if sender._meta.app_label in IGNORED_APPS:
        return
    if sender.__name__ in IGNORED_MODELS:
        return
    if sender == AuditLog:
        return

    user = None
    if hasattr(instance, 'updated_by'):
        user = instance.updated_by

    try:
        AuditLog.objects.create(
            user=user,
            action='DELETE',
            model_name=get_model_name(instance),
            object_id=str(instance.pk),
            object_repr=str(instance)[:255],
            changes='Eliminación del registro',
            timestamp=timezone.now(),
        )
    except Exception:
        pass


@receiver(user_logged_in)
def audit_login(sender, request, user, **kwargs):
    try:
        AuditLog.objects.create(
            user=user,
            action='LOGIN',
            model_name='auth.User',
            object_id=str(user.pk),
            object_repr=str(user),
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '') if request else '',
            timestamp=timezone.now(),
        )
    except Exception:
        pass


@receiver(user_logged_out)
def audit_logout(sender, request, user, **kwargs):
    try:
        if user:
            AuditLog.objects.create(
                user=user,
                action='LOGOUT',
                model_name='auth.User',
                object_id=str(user.pk),
                object_repr=str(user),
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '') if request else '',
                timestamp=timezone.now(),
            )
    except Exception:
        pass


@receiver(user_login_failed)
def audit_login_failed(sender, credentials, request, **kwargs):
    try:
        AuditLog.objects.create(
            user=None,
            action='LOGIN_FAILED',
            model_name='auth.User',
            object_repr=credentials.get('username', credentials.get('email', 'Desconocido')),
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '') if request else '',
            timestamp=timezone.now(),
        )
    except Exception:
        pass


def get_client_ip(request):
    if request is None:
        return None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')
