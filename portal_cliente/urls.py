from django.urls import path
from . import views

app_name = 'portal_cliente'

urlpatterns = [
    path('dashboard/', views.portal_view, name='dashboard'),
]
