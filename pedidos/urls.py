from django.urls import path

from . import views

app_name = 'pedidos'

urlpatterns = [
    path('carrinho/', views.carrinho, name='carrinho'),
    path('carrinho/adicionar/<int:produto_id>/', views.carrinho_adicionar, name='carrinho_adicionar'),
    path('carrinho/atualizar/<int:produto_id>/', views.carrinho_atualizar, name='carrinho_atualizar'),
    path('carrinho/remover/<int:produto_id>/', views.carrinho_remover, name='carrinho_remover'),
    path('pedido/finalizar/', views.pedido_finalizar, name='pedido_finalizar'),
    path('pedido/acompanhar/', views.pedido_acompanhar, name='pedido_acompanhar'),
    path('pedido/<str:codigo>/pagamento/', views.pedido_pagamento, name='pedido_pagamento'),
    path('pedido/<str:codigo>/', views.pedido_detalhe, name='pedido_detalhe'),
]
