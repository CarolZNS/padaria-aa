import secrets

from django.db import models
from django.urls import reverse

from catalogo.models import Product

ALPHA_NUMBER = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
ORDER_NUM_SIZE = 6


def generate_order_code():
    return ''.join(secrets.choice(ALPHA_NUMBER) for _ in range(ORDER_NUM_SIZE))


class Order(models.Model):
    class DeliveryMethod(models.TextChoices):
        PICKUP = 'retirada', 'Retirar na padaria'
        DELIVERY = 'entrega', 'Receber em casa'

    class PaymentTiming(models.TextChoices):
        NOW = 'agora', 'Pagar agora'
        ON_DELIVERY = 'na_entrega', 'Pagar na retirada ou na entrega'

    class PaymentMethod(models.TextChoices):
        PIX = 'pix', 'Pix'
        CARD = 'cartao', 'Cartão'
        CASH = 'dinheiro', 'Dinheiro'

    class Status(models.TextChoices):
        RECEIVED = 'recebido', 'Recebido'
        PREPARING = 'em_preparo', 'Em preparo'
        READY = 'pronto', 'Pronto / saiu para entrega'
        DONE = 'concluido', 'Concluído'
        CANCELLED = 'cancelado', 'Cancelado'

    FLOW = [Status.RECEIVED, Status.PREPARING, Status.READY, Status.DONE]

    codigo = models.CharField(
        'código', max_length=ORDER_NUM_SIZE, unique=True, default=generate_order_code, editable=False
    )
    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20)
    tipo = models.CharField(
        'como receber', max_length=10, choices=DeliveryMethod.choices, default=DeliveryMethod.PICKUP
    )
    endereco = models.CharField('endereço de entrega', max_length=200, blank=True)
    horario_retirada = models.DateTimeField('horário de retirada', null=True, blank=True)
    momento_pagamento = models.CharField(
        'quando pagar', max_length=10, choices=PaymentTiming.choices, default=PaymentTiming.NOW
    )
    forma_pagamento = models.CharField(
        'forma de pagamento', max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.PIX
    )
    pago = models.BooleanField(default=False)
    observacao = models.TextField('observação', blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.RECEIVED)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']
        verbose_name = 'pedido'
        verbose_name_plural = 'pedidos'

    def __str__(self):
        return f'Pedido {self.codigo}'

    def get_absolute_url(self):
        return reverse('pedidos:pedido_detalhe', args=[self.codigo])

    @property
    def total(self):
        return sum(item.subtotal for item in self.itens.all())

    @property
    def is_pickup(self):
        return self.tipo == self.DeliveryMethod.PICKUP

    @property
    def is_cancelled(self):
        return self.status == self.Status.CANCELLED

    @property
    def pays_online(self):
        return self.momento_pagamento == self.PaymentTiming.NOW

    @property
    def awaiting_payment(self):
        return self.pays_online and not self.pago and not self.is_cancelled

    def payment_summary(self):
        if self.pays_online:
            where = 'pelo site'
        else:
            where = 'na retirada' if self.is_pickup else 'na entrega'
        return f'{self.get_forma_pagamento_display()}, {where}'

    def payment_label(self):
        if not self.pays_online:
            return self.payment_summary()
        situation = 'pago' if self.pago else 'aguardando pagamento'
        return f'{self.payment_summary()} ({situation})'

    def _step_label(self, status):
        if status == self.Status.READY:
            return 'Pronto para retirada' if self.is_pickup else 'Saiu para entrega'
        if status == self.Status.DONE:
            return 'Retirado' if self.is_pickup else 'Entregue'
        return status.label

    def steps(self):
        if self.is_cancelled:
            return []
        current_position = self.FLOW.index(self.status)
        return [
            {
                'label': self._step_label(status),
                'done': position < current_position,
                'current': position == current_position,
            }
            for position, status in enumerate(self.FLOW)
        ]

    def status_label(self):
        return 'Cancelado' if self.is_cancelled else self._step_label(self.Status(self.status))


class OrderItem(models.Model):
    pedido = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='itens')
    produto = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField()

    preco_unitario = models.DecimalField('preço unitário', max_digits=7, decimal_places=2)

    class Meta:
        verbose_name = 'item do pedido'
        verbose_name_plural = 'itens do pedido'

    def __str__(self):
        return f'{self.quantidade}x {self.produto}'

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario
