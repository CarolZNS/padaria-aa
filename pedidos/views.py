from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from catalogo.models import Product

from .carrinho import MAX_QUANTITY, Cart
from .forms import OrderForm, QuantityForm
from .models import Order, OrderItem


def _redirect_target_after_add(request):
    target = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        return target
    return 'pedidos:carrinho'


def cart_detail(request):
    cart = Cart(request.session)
    context = {'items': cart.items(), 'total': cart.total, 'max_quantity': MAX_QUANTITY}
    return render(request, 'pedidos/carrinho.html', context)


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, disponivel=True)
    form = QuantityForm(request.POST)
    quantity = form.cleaned_data['quantidade'] if form.is_valid() else 1
    Cart(request.session).add(product.pk, quantity)
    messages.success(request, f'{product.nome} adicionado ao carrinho.')
    return redirect(_redirect_target_after_add(request))


@require_POST
def cart_update(request, product_id):
    form = QuantityForm(request.POST)
    if form.is_valid():
        Cart(request.session).set_quantity(product_id, form.cleaned_data['quantidade'])
    else:
        messages.error(request, f'Informe uma quantidade entre 1 e {MAX_QUANTITY}.')
    return redirect('pedidos:carrinho')


@require_POST
def cart_remove(request, product_id):
    Cart(request.session).remove(product_id)
    return redirect('pedidos:carrinho')


def _create_order(form, cart):
    with transaction.atomic():
        order = form.save()
        OrderItem.objects.bulk_create(
            OrderItem(
                pedido=order,
                produto=item.product,
                quantidade=item.quantity,
                preco_unitario=item.product.preco,
            )
            for item in cart.items()
        )
    return order


def order_checkout(request):
    cart = Cart(request.session)
    items = cart.items()
    if not items:
        messages.info(request, 'Seu carrinho está vazio. Escolha um produto para começar.')
        return redirect('catalogo:produto_lista')

    form = OrderForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        order = _create_order(form, cart)
        cart.clear()
        if order.awaiting_payment:
            return redirect('pedidos:pedido_pagamento', code=order.codigo)
        messages.success(request, 'Pedido recebido. Guarde o código para acompanhar.')
        return redirect(order)

    context = {'form': form, 'items': items, 'total': cart.total}
    return render(request, 'pedidos/checkout.html', context)


def order_track(request):
    code = request.GET.get('codigo', '').strip().upper()
    if code and Order.objects.filter(codigo=code).exists():
        return redirect('pedidos:pedido_detalhe', code=code)
    return render(request, 'pedidos/acompanhar.html', {'code': code})


def order_payment(request, code):
    order = get_object_or_404(Order.objects.prefetch_related('itens__produto'), codigo=code.upper())
    if not order.awaiting_payment:
        return redirect(order)

    if request.method == 'POST':
        # Simulação: nenhum meio de pagamento real é acionado, o pedido só é marcado como pago.
        order.pago = True
        order.save(update_fields=['pago'])
        messages.success(request, 'Pagamento confirmado. Guarde o código para acompanhar.')
        return redirect(order)

    return render(request, 'pedidos/pagamento.html', {'order': order})


def order_detail(request, code):
    order = get_object_or_404(Order.objects.prefetch_related('itens__produto'), codigo=code.upper())
    return render(request, 'pedidos/pedido_detalhe.html', {'order': order})
