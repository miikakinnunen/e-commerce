# catalog/views.py
from django.db.models import Q, Value, IntegerField, Case, When, Count, Min, Max
from django.db.models.functions import Greatest
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.cache import cache

from .models import Book, Author, Brand, Category
from .serializers import BookListSerializer
from .filters import BookFilter

# catalog/views.py (FTS version)
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from django.db.models import F
from django.db import connection


class BookViewSet(viewsets.ReadOnlyModelViewSet):
    pagination_class = None
    queryset = Book.objects.all().select_related("brand", "category").prefetch_related("authors")
    serializer_class = BookListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = BookFilter
    search_fields = ["title", "description", "authors__name", "brand__name", "category__name"]
    ordering_fields = ["price", "title"]  # ✅ add "relevance"
    ordering = ["price"]

    # ------------------------------------------------------
    # Utility: cache key builder
    # ------------------------------------------------------
    def make_cache_key(self, prefix: str, params: dict) -> str:
        normalized = frozenset(params.items())
        return f"{prefix}:{hash(normalized)}"

    # ------------------------------------------------------
    # Override get_queryset() to add relevance dynamically
    # ------------------------------------------------------
    def get_queryset(self):
        qs = self.filter_queryset(super().get_queryset())
        ordering = self.request.query_params.get("ordering")
        search = self.request.query_params.get("search", "").strip()

        # Only annotate when ordering by relevance AND there's a search term
        if ordering and "relevance" in ordering and search:
            if connection.vendor == "postgresql":  
                print("🔍 Using PostgreSQL Full-Text Search")

                vector = (
                    SearchVector("title", weight="A") +
                    SearchVector("description", weight="C") +
                    SearchVector("authors__name", weight="A") +
                    SearchVector("brand__name", weight="C") +
                    SearchVector("category__name", weight="B")
                )
                query = SearchQuery(search)

                qs = qs.annotate(
                    relevance=SearchRank(vector, query)
                ).filter(relevance__gt=0)

                # If ordering=relevance, sort by rank
                qs = qs.order_by(F("relevance").desc()).distinct()

            else:
                print("🔎 Using fallback SQLite relevance simulation")

                qs = qs.annotate(
                    relevance=Greatest(
                        # Approximate "relevance" using manual field weights
                        Case(
                            When(title__icontains=search, then=Value(3)),
                            default=Value(0),
                            output_field=IntegerField(),
                        ),
                        Case(
                            When(description__icontains=search, then=Value(2)),
                            default=Value(0),
                            output_field=IntegerField(),
                        ),
                        Case(
                            When(authors__name__icontains=search, then=Value(2)),
                            default=Value(0),
                            output_field=IntegerField(),
                        ),
                        Case(
                            When(brand__name__icontains=search, then=Value(1)),
                            default=Value(0),
                            output_field=IntegerField(),
                        ),
                    )
                ).order_by(F("relevance").desc()).distinct()
        
        

        return qs

    # ------------------------------------------------------
    # list() with caching
    # ------------------------------------------------------
    def list(self, request, *args, **kwargs):
        params = request.query_params

        cache_key = None
        if not params:
            cache_key = "books:all"
        elif len(params) == 1 and "category" in params and len(params.getlist("category")) == 1:
            category_name = params["category"]
            sanitized = category_name.replace(" ", "_").replace(":", "_")
            cache_key = f"books:category:{sanitized}"

        if cache_key:
            cached = cache.get(cache_key)
            if cached:
                print("CACHED BOOKS LIST RESPONSE")
                return Response(cached)

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data

        if cache_key:
            cache.set(cache_key, data, timeout=300)

        return Response(data)

    # ------------------------------------------------------
    # facets() for filters
    # ------------------------------------------------------
    @action(detail=False, methods=["get"])
    def facets(self, request):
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
            ## Uncommenting lines below makes frontend update slider range to match found books, but it feel clunky for the user
            #"price_min": price_agg["min_price"],
            #"price_max": price_agg["max_price"],
        }

        cache.set(cache_key, data, timeout=60)
        return Response(data)

    # ------------------------------------------------------
    # suggest() endpoint
    # ------------------------------------------------------
    @action(detail=False, methods=["get"])
    def suggest(self, request):
        q = request.query_params.get("q", "").strip()
        if not q:
            return Response({"suggestions": []})

        cache_key = self.make_cache_key("suggest", {"q": q})
        cached = cache.get(cache_key)
        if cached:
            print("CACHED SUGGEST RESPONSE")
            return Response({"suggestions": cached})

        title_qs = Book.objects.filter(title__icontains=q).values_list("title", flat=True).distinct()[:6]
        author_qs = Author.objects.filter(name__icontains=q).values_list("name", flat=True)[:6]
        brand_qs = Brand.objects.filter(name__icontains=q).values_list("name", flat=True)[:6]

        suggestions = []
        for s in list(title_qs) + list(author_qs) + list(brand_qs):
            if s and s not in suggestions:
                suggestions.append(s)
            if len(suggestions) >= 10:
                break

        cache.set(cache_key, suggestions, timeout=120)
        return Response({"suggestions": suggestions})
