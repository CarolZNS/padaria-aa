from django.shortcuts import get_object_or_404, render

from .models import Categoria, Produto


def _produtos_disponiveis():
    return Produto.objects.filter(disponivel=True).select_related('categoria')


def home(request):
    contexto = {
        'destaques': _produtos_disponiveis().filter(destaque=True)[:6],
        'categorias': Categoria.objects.all(),
    }
    return render(request, 'catalogo/home.html', contexto)


def produto_lista(request):
    produtos = _produtos_disponiveis()
    categoria_slug = request.GET.get('categoria', '')
    busca = request.GET.get('q', '').strip()

    if categoria_slug:
        produtos = produtos.filter(categoria__slug=categoria_slug)
    if busca:
        produtos = produtos.filter(nome__icontains=busca)

    contexto = {
        'produtos': produtos,
        'categorias': Categoria.objects.all(),
        'categoria_slug': categoria_slug,
        'busca': busca,
    }
    return render(request, 'catalogo/produto_lista.html', contexto)


def produto_detalhe(request, slug):
    produto = get_object_or_404(_produtos_disponiveis(), slug=slug)
    return render(request, 'catalogo/produto_detalhe.html', {'produto': produto})
