from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['nome', 'slug']
    prepopulated_fields = {'slug': ['nome']}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['nome', 'categoria', 'preco', 'disponivel', 'destaque']
    list_editable = ['preco', 'disponivel', 'destaque']
    list_filter = ['categoria', 'disponivel', 'destaque']
    search_fields = ['nome']
    prepopulated_fields = {'slug': ['nome']}
