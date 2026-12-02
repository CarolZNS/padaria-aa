from django.contrib import admin

from .models import ItemPedido, Pedido


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    autocomplete_fields = ['produto']


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'tipo', 'horario_retirada', 'valor_total', 'pagamento', 'pago', 'status']
    list_editable = ['status']
    list_filter = ['status', 'tipo', 'pago', 'criado_em']
    search_fields = ['codigo', 'nome', 'telefone']
    readonly_fields = ['codigo', 'criado_em']
    inlines = [ItemPedidoInline]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('itens')

    @admin.display(description='pagamento')
    def pagamento(self, pedido):
        return pedido.pagamento_resumo()

    @admin.display(description='total')
    def valor_total(self, pedido):
        return f'R$ {pedido.total:.2f}'.replace('.', ',')
