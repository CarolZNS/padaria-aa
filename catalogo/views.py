from django.shortcuts import get_object_or_404, render

from .models import Category, Product


def _available_products():
    return Product.objects.filter(disponivel=True).select_related('categoria')


def home(request):
    context = {
        'featured_products': _available_products().filter(destaque=True)[:6],
        'categories': Category.objects.all(),
    }
    return render(request, 'catalogo/home.html', context)


def product_list(request):
    products = _available_products()
    category_slug = request.GET.get('categoria', '')
    search = request.GET.get('q', '').strip()

    if category_slug:
        products = products.filter(categoria__slug=category_slug)
    if search:
        products = products.filter(nome__icontains=search)

    context = {
        'products': products,
        'categories': Category.objects.all(),
        'category_slug': category_slug,
        'search': search,
    }
    return render(request, 'catalogo/produto_lista.html', context)


def product_detail(request, slug):
    product = get_object_or_404(_available_products(), slug=slug)
    return render(request, 'catalogo/produto_detalhe.html', {'product': product})
