# Pãodaria Maria

Site de pedidos online para uma padaria, feito com Django. O cliente escolhe os produtos, marca um horário para retirar no balcão (sem fila) ou pede entrega em casa (sem deslocamento) e acompanha o pedido por um código

## Funcionalidades

- Catálogo de produtos com filtro por categoria e busca por nome
- Carrinho de compras guardado na sessão, sem necessidade de cadastro
- Pedido com retirada agendada ou entrega, e pagamento na retirada ou na entrega
- Acompanhamento do pedido por código
- Painel administrativo para gerenciar produtos, categorias e o andamento dos pedidos

## Tecnologias usadas

- Python 3.13
- Django 6.1
- SQLite
- HTML e CSS

## Como rodar

Primeiro clone o repositório:
```bash
git clone git@github.com:CarolZNS/padaria-aa.git
```

Rode o python, instale o requirements:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py loaddata catalogo_inicial
python manage.py createsuperuser
python manage.py runserver
```

- Site: http://127.0.0.1:8000/
- Painel administrativo: http://127.0.0.1:8000/admin/

## Estrutura de pastas

```
config/      configurações do projeto e rotas principais
catalogo/    categorias e produtos (models, views, templates, dados iniciais)
pedidos/     carrinho, finalização e acompanhamento de pedidos
templates/   layout base compartilhado
static/      folha de estilos e ícones
docs/        documentação de desenvolvimento e prints
```
