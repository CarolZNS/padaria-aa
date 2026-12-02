from dataclasses import dataclass
from decimal import Decimal

from catalogo.models import Produto

CHAVE_SESSAO = 'carrinho'
QUANTIDADE_MAXIMA = 50


@dataclass
class ItemCarrinho:
    produto: Produto
    quantidade: int

    @property
    def subtotal(self) -> Decimal:
        return self.produto.preco * self.quantidade


class Carrinho:
    def __init__(self, session):
        self._session = session
        self._quantidades = dict(session.get(CHAVE_SESSAO, {}))

    def _salvar(self):
        self._session[CHAVE_SESSAO] = self._quantidades

    def adicionar(self, produto_id, quantidade=1):
        atual = self._quantidades.get(str(produto_id), 0)
        self.definir_quantidade(produto_id, atual + quantidade)

    def definir_quantidade(self, produto_id, quantidade):
        self._quantidades[str(produto_id)] = min(quantidade, QUANTIDADE_MAXIMA)
        self._salvar()

    def remover(self, produto_id):
        self._quantidades.pop(str(produto_id), None)
        self._salvar()

    def limpar(self):
        self._quantidades = {}
        self._salvar()

    def itens(self):
        produtos = Produto.objects.filter(pk__in=self._quantidades.keys(), disponivel=True)
        return [ItemCarrinho(produto, self._quantidades[str(produto.pk)]) for produto in produtos]

    @property
    def total(self):
        return sum((item.subtotal for item in self.itens()), Decimal('0'))

    @property
    def quantidade_total(self):
        return sum(self._quantidades.values())

    def __bool__(self):
        return bool(self._quantidades)
