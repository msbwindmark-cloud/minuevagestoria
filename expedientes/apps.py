from django.apps import AppConfig


class ExpedientesConfig(AppConfig):
    name = 'expedientes'

    def ready(self):
        import expedientes.signals
