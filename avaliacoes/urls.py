from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='avaliacoes/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('cadastro/', views.cadastro, name='cadastro'),
    path('avaliar/', views.nova_avaliacao, name='nova_avaliacao'),
    path('avaliacoes/<int:avaliacao_id>/editar/', views.editar_avaliacao, name='editar_avaliacao'),
    path('avaliacoes/<int:avaliacao_id>/excluir/', views.excluir_avaliacao, name='excluir_avaliacao'),
    path('criterios/', views.criterios, name='criterios'),
    path('criterios/<int:criterio_id>/excluir/', views.excluir_criterio, name='excluir_criterio'),
]