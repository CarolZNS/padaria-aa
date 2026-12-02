from .carrinho import Cart


def cart(request):
    return {'cart_quantity': Cart(request.session).total_quantity}
