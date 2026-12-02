from django.urls import path

from . import views

app_name = 'catalogo'

urlpatterns = [
    path('', views.home, name='home'),
    path('produtos/', views.product_list, name='produto_lista'),
    path('produtos/<slug:slug>/', views.product_detail, name='produto_detalhe'),
]
