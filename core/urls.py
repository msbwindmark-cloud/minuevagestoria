from django.urls import path
from . import views
from . import kanban_views
from . import buscador_views
from . import calculadora_views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('kanban/', kanban_views.kanban_view, name='kanban'),
    path('buscador/', buscador_views.buscador_global, name='buscador'),
    path('calculadora-retribucion/', calculadora_views.calculadora_retribucion, name='calculadora_retribucion'),
]
