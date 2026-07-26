from .models import AuditLog
from django.utils import timezone
from django.contrib.auth.models import AnonymousUser


class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.path.startswith('/admin') and request.user and not isinstance(request.user, AnonymousUser):
            if request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
                AuditLog.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    action='VIEW' if request.method == 'GET' else 'UPDATE',
                    model_name='Admin',
                    object_repr=request.path,
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                )
        return None

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
