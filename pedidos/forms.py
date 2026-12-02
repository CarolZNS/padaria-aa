from datetime import time

from django import forms
from django.utils import timezone

from .carrinho import QUANTIDADE_MAXIMA
from .models import Pedido

ABERTURA = time(6, 0)
FECHAMENTO = time(20, 0)
FORMATO_DATETIME_LOCAL = '%Y-%m-%dT%H:%M'


class QuantidadeForm(forms.Form):
    quantidade = forms.IntegerField(min_value=1, max_value=QUANTIDADE_MAXIMA, initial=1)


class PedidoForm(forms.ModelForm):
    horario_retirada = forms.DateTimeField(
        label='Horário de retirada',
        required=False,
        input_formats=[FORMATO_DATETIME_LOCAL],
        widget=forms.DateTimeInput(format=FORMATO_DATETIME_LOCAL, attrs={'type': 'datetime-local'}),
        help_text='Atendemos todos os dias, das 6h às 20h.',
    )

    class Meta:
        model = Pedido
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
        agora = timezone.localtime().strftime(FORMATO_DATETIME_LOCAL)
        self.fields['horario_retirada'].widget.attrs['min'] = agora

    def clean_horario_retirada(self):
        horario = self.cleaned_data['horario_retirada']
        if horario is None:
            return horario
        if horario <= timezone.now():
            raise forms.ValidationError('Escolha um horário a partir de agora.')
        if not ABERTURA <= timezone.localtime(horario).time() <= FECHAMENTO:
            raise forms.ValidationError('Escolha um horário entre 6h e 20h.')
        return horario

    def clean(self):
        dados = super().clean()
        tipo = dados.get('tipo')
        if tipo == Pedido.Tipo.ENTREGA:
            dados['horario_retirada'] = None
            if not dados.get('endereco'):
                self.add_error('endereco', 'Informe o endereço para a entrega.')
        if tipo == Pedido.Tipo.RETIRADA:
            dados['endereco'] = ''
            if not dados.get('horario_retirada') and 'horario_retirada' not in self.errors:
                self.add_error('horario_retirada', 'Informe quando você vem buscar.')
        paga_agora = dados.get('momento_pagamento') == Pedido.MomentoPagamento.AGORA
        if paga_agora and dados.get('forma_pagamento') == Pedido.Pagamento.DINHEIRO:
            self.add_error('forma_pagamento', 'Para pagar agora, escolha Pix ou cartão.')
        return dados
