import django_filters
from .models import Producto


class ProductoFilter(django_filters.FilterSet):
    # ?categoria=pokemon  (filtra por el slug de la categoría)
    categoria = django_filters.CharFilter(field_name="categoria__slug")
    # ?precio_min=1000&precio_max=3000
    precio_min = django_filters.NumberFilter(field_name="precio", lookup_expr="gte")
    precio_max = django_filters.NumberFilter(field_name="precio", lookup_expr="lte")

    class Meta:
        model = Producto
        fields = ["categoria", "precio_min", "precio_max"]