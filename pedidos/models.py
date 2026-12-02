import secrets

from django.db import models
from django.urls import reverse

from catalogo.models import Produto

# Sem 0/O e 1/I para o cliente não errar ao digitar o código.
ALFABETO_CODIGO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
TAMANHO_CODIGO = 6


def gerar_codigo():
    return ''.join(secrets.choice(ALFABETO_CODIGO) for _ in range(TAMANHO_CODIGO))


class Pedido(models.Model):
    class Tipo(models.TextChoices):
        RETIRADA = 'retirada', 'Retirar na padaria'
        ENTREGA = 'entrega', 'Receber em casa'

    class MomentoPagamento(models.TextChoices):
        AGORA = 'agora', 'Pagar agora'
        NA_ENTREGA = 'na_entrega', 'Pagar na retirada ou na entrega'

    class Pagamento(models.TextChoices):
        PIX = 'pix', 'Pix'
        CARTAO = 'cartao', 'Cartão'
        DINHEIRO = 'dinheiro', 'Dinheiro'

    class Status(models.TextChoices):
        RECEBIDO = 'recebido', 'Recebido'
        EM_PREPARO = 'em_preparo', 'Em preparo'
        PRONTO = 'pronto', 'Pronto / saiu para entrega'
        CONCLUIDO = 'concluido', 'Concluído'
        CANCELADO = 'cancelado', 'Cancelado'

    FLUXO = [Status.RECEBIDO, Status.EM_PREPARO, Status.PRONTO, Status.CONCLUIDO]

    codigo = models.CharField('código', max_length=TAMANHO_CODIGO, unique=True, default=gerar_codigo, editable=False)
    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20)
    tipo = models.CharField('como receber', max_length=10, choices=Tipo.choices, default=Tipo.RETIRADA)
    endereco = models.CharField('endereço de entrega', max_length=200, blank=True)
    horario_retirada = models.DateTimeField('horário de retirada', null=True, blank=True)
    momento_pagamento = models.CharField(
        'quando pagar', max_length=10, choices=MomentoPagamento.choices, default=MomentoPagamento.AGORA
    )
    forma_pagamento = models.CharField('forma de pagamento', max_length=10, choices=Pagamento.choices, default=Pagamento.PIX)
    pago = models.BooleanField(default=False)
    observacao = models.TextField('observação', blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.RECEBIDO)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return f'Pedido {self.codigo}'

    def get_absolute_url(self):
        return reverse('pedidos:pedido_detalhe', args=[self.codigo])

    @property
    def total(self):
        return sum(item.subtotal for item in self.itens.all())

    @property
    def cancelado(self):
        return self.status == self.Status.CANCELADO

    @property
    def paga_pelo_site(self):
        return self.momento_pagamento == self.MomentoPagamento.AGORA

    @property
    def aguardando_pagamento(self):
        return self.paga_pelo_site and not self.pago and not self.cancelado

    def pagamento_resumo(self):
        if self.paga_pelo_site:
            onde = 'pelo site'
        else:
            onde = 'na retirada' if self.tipo == self.Tipo.RETIRADA else 'na entrega'
        return f'{self.get_forma_pagamento_display()}, {onde}'

    def pagamento_para_cliente(self):
        if not self.paga_pelo_site:
            return self.pagamento_resumo()
        situacao = 'pago' if self.pago else 'aguardando pagamento'
        return f'{self.pagamento_resumo()} ({situacao})'

    def _rotulo_etapa(self, status):
        if status == self.Status.PRONTO:
            return 'Pronto para retirada' if self.tipo == self.Tipo.RETIRADA else 'Saiu para entrega'
        if status == self.Status.CONCLUIDO:
            return 'Retirado' if self.tipo == self.Tipo.RETIRADA else 'Entregue'
        return status.label

    def etapas(self):
        if self.cancelado:
            return []
        posicao_atual = self.FLUXO.index(self.status)
        return [
            {
                'rotulo': self._rotulo_etapa(status),
                'feita': posicao < posicao_atual,
                'atual': posicao == posicao_atual,
            }
            for posicao, status in enumerate(self.FLUXO)
        ]

    def status_para_cliente(self):
        return 'Cancelado' if self.cancelado else self._rotulo_etapa(self.Status(self.status))


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens')
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField()
    # Cópia do preço no momento da compra: mudar o preço do produto não altera pedidos antigos.
    preco_unitario = models.DecimalField('preço unitário', max_digits=7, decimal_places=2)

    class Meta:
        verbose_name = 'item do pedido'
        verbose_name_plural = 'itens do pedido'

    def __str__(self):
        return f'{self.quantidade}x {self.produto}'

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario
