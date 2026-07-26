from django.urls import path
from . import views

app_name = 'portal_cliente'

urlpatterns = [
    path('dashboard/', views.portal_view, name='dashboard'),
    path('enviar-mensaje/', views.portal_enviar_mensaje, name='enviar_mensaje'),
    path('subir-documento/', views.portal_subir_documento, name='subir_documento'),
]
