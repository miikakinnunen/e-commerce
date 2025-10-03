import django_filters
from .models import Book, Category, Brand
from django.db.utils import ProgrammingError # Import the specific error type

# 1. Deferred loading for Category choices
def get_category_choices():
    """Fetches category names for filter choices only when needed."""
    try:
        # Query the database to get all category names and return them as (value, label) tuples
        return [(c.name, c.name) for c in Category.objects.all().order_by('name')]
    except ProgrammingError:
        # This catches the "relation does not exist" error during initial migration
        return []

# 2. Deferred loading for Brand choices
def get_brand_choices():
    """Fetches brand names for filter choices only when needed."""
    try:
        # Query the database to get all brand names and return them as (value, label) tuples
        return [(b.name, b.name) for b in Brand.objects.all().order_by('name')]
    except ProgrammingError:
        # This catches the "relation does not exist" error during initial migration
        return []


class BookFilter(django_filters.FilterSet):
    price_min = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    price_max = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    in_stock = django_filters.BooleanFilter(method="filter_in_stock")

    category = django_filters.MultipleChoiceFilter(
        field_name="category__name", 
        lookup_expr="iexact",
        # PASS THE FUNCTION REFERENCE, NOT THE RESULT!
        choices=get_category_choices
    )
    brand = django_filters.MultipleChoiceFilter(
        field_name="brand__name", 
        lookup_expr="iexact",
        # PASS THE FUNCTION REFERENCE, NOT THE RESULT!
        choices=get_brand_choices
    )
    author = django_filters.CharFilter(field_name="authors__name", lookup_expr="icontains")

    class Meta:
        model = Book
        fields = ["category", "brand", "author", "price_min", "price_max", "in_stock"]

    def filter_in_stock(self, queryset, name, value):
        return queryset.filter(stock_quantity__gt=0) if value else queryset
    

##first draft, does not support search results by multiple
# import django_filters
# from .models import Book

# class BookFilter(django_filters.FilterSet):
#     price_min = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
#     price_max = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
#     in_stock = django_filters.BooleanFilter(method="filter_in_stock")
#     category = django_filters.CharFilter(field_name="category__name", lookup_expr="iexact")
#     brand = django_filters.CharFilter(field_name="brand__name", lookup_expr="iexact")
#     author = django_filters.CharFilter(field_name="authors__name", lookup_expr="icontains")

#     class Meta:
#         model = Book
#         fields = ["category", "brand", "author", "price_min", "price_max", "in_stock"]

#     def filter_in_stock(self, queryset, name, value):
#         return queryset.filter(stock_quantity__gt=0) if value else queryset