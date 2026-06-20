from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # ... Tus otras rutas (rastreo, catálogo, etc.) ...
    
    # RUTAS DE AUTENTICACIÓN Y GESTIÓN
    path('', views.rastreo_pedido, name='rastreo_pedido'),
    path('catalogo/', views.catalogo_publico, name='catalogo'), # Aquí está tu catálogo
    path('login/', auth_views.LoginView.as_view(template_name='taller/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('gestionar/', views.panel_gestion, name='panel_gestion'),
    path('gestionar/pedido/<int:pedido_id>/cambiar-estado/', views.cambiar_estado_pedido, name='cambiar_estado_pedido'),

]