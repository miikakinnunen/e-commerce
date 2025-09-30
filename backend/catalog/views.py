# catalog/views.py
from django.shortcuts import render
from django.core.cache import cache
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Min, Max

from .models import Book, Author, Brand, Category
from .serializers import BookListSerializer
from .filters import BookFilter

import urllib.parse

class BookViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /api/books/            -> list & filter (faceted)
    /api/books/{pk}/       -> detail
    /api/books/facets/     -> facet counts for current filter
    /api/books/suggest/?q=  -> dynamic suggestions
    """
    pagination_class = None # commenting this out changes frontend to paginated version
    queryset = Book.objects.all().select_related("brand", "category").prefetch_related("authors")
    serializer_class = BookListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = BookFilter
    search_fields = ["title", "description", "authors__name", "brand__name", "category__name"]
    ordering_fields = ["price", "title"]
    ordering = ["price"]

    

    # ---------------------------
    # 🔑 Utility: Build normalized cache key
    # ---------------------------
    def make_cache_key(self, prefix: str, params: dict) -> str:
        """
        Build a stable cache key:
        - prefix differentiates "facets", "suggest", etc.
        - frozenset ensures query param order doesn’t matter.
        """
        normalized = frozenset(params.items())  # order-independent
        return f"{prefix}:{hash(normalized)}"
    
    def list(self, request, *args, **kwargs):
        params = request.query_params
        
        cache_key = None
        if not params:
            # Case 1: no filters at all → "all books"
            cache_key = "books:all"
        elif len(params) == 1 and 'category' in params and len(params.getlist('category')) == 1:
            # Case 2: exactly one parameter, it's 'category', and only one category value
            category_name = params['category']
            # Sanitize the category name for cache key
            sanitized_category = category_name.replace(' ', '_').replace(':', '_')
            cache_key = f"books:category:{sanitized_category}"

        if cache_key:
            cached = cache.get(cache_key)
            if cached:
                print("CACHED BOOKS LIST RESPONSE")
                return Response(cached)

        # If not cached, proceed with normal queryset filtering
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data

        if cache_key:
            cache.set(cache_key, data, timeout=60 * 5)  # cache for 5 min

        return Response(data)

    @action(detail=False, methods=["get"])
    def facets(self, request):
        """
        Returns counts for categories and brands (respecting current filters).
        Useful to populate facet UIs on the frontend.
        """
        cache_key = self.make_cache_key("facets", request.query_params)
        cached = cache.get(cache_key)
        if cached:
            print("CACHED FACET RESPONSE")
            return Response(cached)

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

        data = {
            "categories": list(categories),
            "brands": list(brands),
            "price_min": price_agg["min_price"],
            "price_max": price_agg["max_price"],
        }

        cache.set(cache_key, data, timeout=60)  # 1 minute TTL
        return Response(data)

    @action(detail=False, methods=["get"])
    def suggest(self, request):
        """
        Simple dynamic suggestions: titles, authors, brands.
        Cached briefly because multiple users often search for the same term.
        """
        q = request.query_params.get("q", "").strip()
        if not q:
            return Response({"suggestions": []})

        cache_key = self.make_cache_key("suggest", {"q": q})
        cached = cache.get(cache_key)
        if cached:
            print("CACHED SUGGEST RESPONSE")
            return Response({"suggestions": cached})

        # titles
        book_field_names = [f.name for f in Book._meta.get_fields()]
        title_field = "title" if "title" in book_field_names else "name"
        title_qs = (
            Book.objects.filter(**{f"{title_field}__icontains": q})
            .values_list(title_field, flat=True)
            .distinct()[:6]
        )

        author_qs = Author.objects.filter(name__icontains=q).values_list("name", flat=True)[:6]
        brand_qs = Brand.objects.filter(name__icontains=q).values_list("name", flat=True)[:6]

        # merge + dedupe
        suggestions = []
        for s in list(title_qs) + list(author_qs) + list(brand_qs):
            if s and s not in suggestions:
                suggestions.append(s)
            if len(suggestions) >= 10:
                break

        cache.set(cache_key, suggestions, timeout=120)  # 2 minutes TTL
        return Response({"suggestions": suggestions})
