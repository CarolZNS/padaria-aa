from .carrinho import Carrinho


def carrinho(request):
    return {'carrinho_quantidade': Carrinho(request.session).quantidade_total}
