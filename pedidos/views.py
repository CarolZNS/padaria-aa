from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from catalogo.models import Produto

from .carrinho import QUANTIDADE_MAXIMA, Carrinho
from .forms import PedidoForm, QuantidadeForm
from .models import ItemPedido, Pedido


def _destino_apos_adicionar(request):
    destino = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        return destino
    return 'pedidos:carrinho'


def carrinho(request):
    carrinho = Carrinho(request.session)
    contexto = {'itens': carrinho.itens(), 'total': carrinho.total, 'quantidade_maxima': QUANTIDADE_MAXIMA}
    return render(request, 'pedidos/carrinho.html', contexto)


@require_POST
def carrinho_adicionar(request, produto_id):
    produto = get_object_or_404(Produto, pk=produto_id, disponivel=True)
    form = QuantidadeForm(request.POST)
    quantidade = form.cleaned_data['quantidade'] if form.is_valid() else 1
    Carrinho(request.session).adicionar(produto.pk, quantidade)
    messages.success(request, f'{produto.nome} adicionado ao carrinho.')
    return redirect(_destino_apos_adicionar(request))


@require_POST
def carrinho_atualizar(request, produto_id):
    form = QuantidadeForm(request.POST)
    if form.is_valid():
        Carrinho(request.session).definir_quantidade(produto_id, form.cleaned_data['quantidade'])
    else:
        messages.error(request, f'Informe uma quantidade entre 1 e {QUANTIDADE_MAXIMA}.')
    return redirect('pedidos:carrinho')


@require_POST
def carrinho_remover(request, produto_id):
    Carrinho(request.session).remover(produto_id)
    return redirect('pedidos:carrinho')


def _criar_pedido(form, carrinho):
    with transaction.atomic():
        pedido = form.save()
        ItemPedido.objects.bulk_create(
            ItemPedido(
                pedido=pedido,
                produto=item.produto,
                quantidade=item.quantidade,
                preco_unitario=item.produto.preco,
            )
            for item in carrinho.itens()
        )
    return pedido


def pedido_finalizar(request):
    carrinho = Carrinho(request.session)
    itens = carrinho.itens()
    if not itens:
        messages.info(request, 'Seu carrinho está vazio. Escolha um produto para começar.')
        return redirect('catalogo:produto_lista')

    form = PedidoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        pedido = _criar_pedido(form, carrinho)
        carrinho.limpar()
        if pedido.aguardando_pagamento:
            return redirect('pedidos:pedido_pagamento', codigo=pedido.codigo)
        messages.success(request, 'Pedido recebido. Guarde o código para acompanhar.')
        return redirect(pedido)

    contexto = {'form': form, 'itens': itens, 'total': carrinho.total}
    return render(request, 'pedidos/checkout.html', contexto)


def pedido_acompanhar(request):
    codigo = request.GET.get('codigo', '').strip().upper()
    if codigo and Pedido.objects.filter(codigo=codigo).exists():
        return redirect('pedidos:pedido_detalhe', codigo=codigo)
    return render(request, 'pedidos/acompanhar.html', {'codigo': codigo})


def pedido_pagamento(request, codigo):
    pedido = get_object_or_404(Pedido.objects.prefetch_related('itens__produto'), codigo=codigo.upper())
    if not pedido.aguardando_pagamento:
        return redirect(pedido)

    if request.method == 'POST':
        # Simulação: nenhum meio de pagamento real é acionado, o pedido só é marcado como pago.
        pedido.pago = True
        pedido.save(update_fields=['pago'])
        messages.success(request, 'Pagamento confirmado. Guarde o código para acompanhar.')
        return redirect(pedido)

    return render(request, 'pedidos/pagamento.html', {'pedido': pedido})


def pedido_detalhe(request, codigo):
    pedido = get_object_or_404(Pedido.objects.prefetch_related('itens__produto'), codigo=codigo.upper())
    return render(request, 'pedidos/pedido_detalhe.html', {'pedido': pedido})
