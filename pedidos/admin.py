from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    autocomplete_fields = ['produto']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'tipo', 'horario_retirada', 'order_total', 'payment', 'pago', 'status']
    list_editable = ['status']
    list_filter = ['status', 'tipo', 'pago', 'criado_em']
    search_fields = ['codigo', 'nome', 'telefone']
    readonly_fields = ['codigo', 'criado_em']
    inlines = [OrderItemInline]

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('itens')

    @admin.display(description='pagamento')
    def payment(self, order):
        return order.payment_summary()

    @admin.display(description='total')
    def order_total(self, order):
        return f'R$ {order.total:.2f}'.replace('.', ',')
