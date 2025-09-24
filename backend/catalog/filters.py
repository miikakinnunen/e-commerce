import django_filters
from .models import Book

class BookFilter(django_filters.FilterSet):
    price_min = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    price_max = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    in_stock = django_filters.BooleanFilter(method="filter_in_stock")
    category = django_filters.CharFilter(field_name="category__name", lookup_expr="iexact")
    brand = django_filters.CharFilter(field_name="brand__name", lookup_expr="iexact")
    author = django_filters.CharFilter(field_name="authors__name", lookup_expr="icontains")

    class Meta:
        model = Book
        fields = ["category", "brand", "author", "price_min", "price_max", "in_stock"]

    def filter_in_stock(self, queryset, name, value):
        return queryset.filter(stock_quantity__gt=0) if value else queryset
