from dataclasses import dataclass
from decimal import Decimal

from catalogo.models import Product

SESSION_KEY = 'carrinho'
MAX_QUANTITY = 50


@dataclass
class CartItem:
    product: Product
    quantity: int

    @property
    def subtotal(self) -> Decimal:
        return self.product.preco * self.quantity


class Cart:
    def __init__(self, session):
        self._session = session
        self._quantities = dict(session.get(SESSION_KEY, {}))

    def _save(self):
        self._session[SESSION_KEY] = self._quantities

    def add(self, product_id, quantity=1):
        current = self._quantities.get(str(product_id), 0)
        self.set_quantity(product_id, current + quantity)

    def set_quantity(self, product_id, quantity):
        self._quantities[str(product_id)] = min(quantity, MAX_QUANTITY)
        self._save()

    def remove(self, product_id):
        self._quantities.pop(str(product_id), None)
        self._save()

    def clear(self):
        self._quantities = {}
        self._save()

    def items(self):
        products = Product.objects.filter(pk__in=self._quantities.keys(), disponivel=True)
        return [CartItem(product, self._quantities[str(product.pk)]) for product in products]

    @property
    def total(self):
        return sum((item.subtotal for item in self.items()), Decimal('0'))

    @property
    def total_quantity(self):
        return sum(self._quantities.values())

    def __bool__(self):
        return bool(self._quantities)
