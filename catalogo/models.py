from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models
from django.templatetags.static import static
from django.urls import reverse

DEFAULT_ICON = 'img/produtos/pao.png'
ICONS_BY_CATEGORY = {
    'paes': 'img/produtos/pao.png',
    'doces': 'img/produtos/muffin.png',
    'salgados': 'img/produtos/croissant.png',
}


class Category(models.Model):
    nome = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)

    class Meta:
        ordering = ['nome']
        verbose_name = 'categoria'
        verbose_name_plural = 'categorias'

    def __str__(self):
        return self.nome


class Product(models.Model):
    categoria = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='produtos')
    nome = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    descricao = models.TextField('descrição', blank=True)
    preco = models.DecimalField('preço', max_digits=7, decimal_places=2, validators=[MinValueValidator(0)])
    # FileField em vez de ImageField para não exigir a dependência Pillow.
    imagem = models.FileField(
        upload_to='produtos/',
        blank=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
    )
    disponivel = models.BooleanField('disponível', default=True)
    destaque = models.BooleanField(default=False)

    class Meta:
        ordering = ['categoria__nome', 'nome']
        verbose_name = 'produto'
        verbose_name_plural = 'produtos'

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return reverse('catalogo:produto_detalhe', args=[self.slug])

    @property
    def image_url(self):
        if self.imagem:
            return self.imagem.url
        return static(ICONS_BY_CATEGORY.get(self.categoria.slug, DEFAULT_ICON))
