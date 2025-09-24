from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets, filters, status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Min, Max
from .models import Book, Author, Brand, Category
from .serializers import BookListSerializer
from .filters import BookFilter

class BookViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /api/books/            -> list & filter (faceted)
    /api/books/{pk}/       -> detail
    /api/books/facets/     -> facet counts for current filter
    /api/books/suggest/?q=  -> dynamic suggestions
    """
    queryset = Book.objects.all().select_related("brand", "category").prefetch_related("authors")
    serializer_class = BookListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = BookFilter
    search_fields = ["title", "description", "authors__name", "brand__name", "category__name"]
    ordering_fields = ["price", "title"]


    #THESE CAN WORK IF YOU USE CUSTOM SEARCH FILTERS AT filter_backends
    # # dynamic search fields: choose title OR name depending on your model
    # def get_search_fields(self, view=None):
    #     # Build list dynamically so code works whether field is `title` or `name`
    #     book_field_names = [f.name for f in Book._meta.get_fields()]
    #     title_field = "title" if "title" in book_field_names else "name"
    #     return [title_field, "description", "authors__name", "brand__name", "category__name"]

    # # allow ordering by price, title/name, stock
    # def get_ordering_fields(self):
    #     book_field_names = [f.name for f in Book._meta.get_fields()]
    #     title_field = "title" if "title" in book_field_names else "name"
    #     return ["price", title_field, "stock_quantity"]

    ordering = ["price"]

    @action(detail=False, methods=["get"])
    def facets(self, request):
        """
        Returns counts for categories and brands (respecting current filters).
        Useful to populate facet UIs on the frontend.
        """
        qs = self.filter_queryset(self.get_queryset())
        categories = (
            qs.values("category__id", "category__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        brands = (
            qs.values("brand__id", "brand__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        price_agg = qs.aggregate(min_price=Min("price"), max_price=Max("price"))
        return Response(
            {
                "categories": list(categories),
                "brands": list(brands),
                "price_min": price_agg["min_price"],
                "price_max": price_agg["max_price"],
            }
        )

    @action(detail=False, methods=["get"])
    def suggest(self, request):
        """
        Simple dynamic suggestions: titles, authors, brands.
        Returns a short, de-duplicated list. Lightweight and fast for small/medium datasets.
        """
        q = request.query_params.get("q", "").strip()
        if not q:
            return Response({"suggestions": []})

        # titles (use icontains for simple substring suggestions)
        book_field_names = [f.name for f in Book._meta.get_fields()]
        title_field = "title" if "title" in book_field_names else "name"
        title_qs = (
            Book.objects.filter(**{f"{title_field}__icontains": q})
            .values_list(title_field, flat=True)
            .distinct()[:6]
        )

        author_qs = Author.objects.filter(name__icontains=q).values_list("name", flat=True)[:6]
        brand_qs = Brand.objects.filter(name__icontains=q).values_list("name", flat=True)[:6]

        # merge while preserving order and deduplicate
        suggestions = []
        for s in list(title_qs) + list(author_qs) + list(brand_qs):
            if s and s not in suggestions:
                suggestions.append(s)
            if len(suggestions) >= 10:
                break

        return Response({"suggestions": suggestions})
