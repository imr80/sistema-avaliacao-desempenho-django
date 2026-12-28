from django.urls import path
from . import views

urlpatterns = [
    path('produtos/cadastrar/', views.cadastro_produto, name='cadastro_produto'),
]