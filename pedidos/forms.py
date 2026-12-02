from datetime import time

from django import forms
from django.utils import timezone

from .carrinho import MAX_QUANTITY
from .models import Order

OPENING_TIME = time(6, 0)
CLOSING_TIME = time(20, 0)
DATETIME_LOCAL_FORMAT = '%Y-%m-%dT%H:%M'


class QuantityForm(forms.Form):
    quantidade = forms.IntegerField(min_value=1, max_value=MAX_QUANTITY, initial=1)


class OrderForm(forms.ModelForm):
    horario_retirada = forms.DateTimeField(
        label='Horário de retirada',
        required=False,
        input_formats=[DATETIME_LOCAL_FORMAT],
        widget=forms.DateTimeInput(format=DATETIME_LOCAL_FORMAT, attrs={'type': 'datetime-local'}),
        help_text='Atendemos todos os dias, das 6h às 20h.',
    )

    class Meta:
        model = Order
        fields = [
            'nome', 'telefone', 'tipo', 'horario_retirada', 'endereco',
            'momento_pagamento', 'forma_pagamento', 'observacao',
        ]
        widgets = {
            'tipo': forms.RadioSelect,
            'momento_pagamento': forms.RadioSelect,
            'forma_pagamento': forms.RadioSelect,
            'telefone': forms.TextInput(attrs={'type': 'tel', 'autocomplete': 'tel', 'placeholder': '(11) 91234-5678'}),
            'nome': forms.TextInput(attrs={'autocomplete': 'name'}),
            'endereco': forms.TextInput(attrs={'autocomplete': 'street-address', 'placeholder': 'Rua, número, bairro'}),
            'observacao': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Ex.: pão bem moreninho, troco para R$ 50'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        now = timezone.localtime().strftime(DATETIME_LOCAL_FORMAT)
        self.fields['horario_retirada'].widget.attrs['min'] = now

    def clean_horario_retirada(self):
        pickup_time = self.cleaned_data['horario_retirada']
        if pickup_time is None:
            return pickup_time
        if pickup_time <= timezone.now():
            raise forms.ValidationError('Escolha um horário a partir de agora.')
        if not OPENING_TIME <= timezone.localtime(pickup_time).time() <= CLOSING_TIME:
            raise forms.ValidationError('Escolha um horário entre 6h e 20h.')
        return pickup_time

    def clean(self):
        data = super().clean()
        delivery_method = data.get('tipo')
        if delivery_method == Order.DeliveryMethod.DELIVERY:
            data['horario_retirada'] = None
            if not data.get('endereco'):
                self.add_error('endereco', 'Informe o endereço para a entrega.')
        if delivery_method == Order.DeliveryMethod.PICKUP:
            data['endereco'] = ''
            if not data.get('horario_retirada') and 'horario_retirada' not in self.errors:
                self.add_error('horario_retirada', 'Informe quando você vem buscar.')
        pays_now = data.get('momento_pagamento') == Order.PaymentTiming.NOW
        if pays_now and data.get('forma_pagamento') == Order.PaymentMethod.CASH:
            self.add_error('forma_pagamento', 'Para pagar agora, escolha Pix ou cartão.')
        return data
