from django.urls import path

from . import views

app_name = 'pedidos'

urlpatterns = [
    path('carrinho/', views.cart_detail, name='carrinho'),
    path('carrinho/adicionar/<int:product_id>/', views.cart_add, name='carrinho_adicionar'),
    path('carrinho/atualizar/<int:product_id>/', views.cart_update, name='carrinho_atualizar'),
    path('carrinho/remover/<int:product_id>/', views.cart_remove, name='carrinho_remover'),
    path('pedido/finalizar/', views.order_checkout, name='pedido_finalizar'),
    path('pedido/acompanhar/', views.order_track, name='pedido_acompanhar'),
    path('pedido/<str:code>/pagamento/', views.order_payment, name='pedido_pagamento'),
    path('pedido/<str:code>/', views.order_detail, name='pedido_detalhe'),
]
