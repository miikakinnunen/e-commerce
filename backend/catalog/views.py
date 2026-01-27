# catalog/views.py
from django.db.models import Q, Value, IntegerField, Case, When, Count, Min, Max
from django.db.models.functions import Greatest
from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.cache import cache

from .models import Book, Author, Brand, Category, Review
from .serializers import BookListSerializer, ReviewSerializer, ReviewCreateSerializer, BookSuggestionSerializer
from .filters import BookFilter

# catalog/views.py (FTS version)
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from django.db.models import F
from django.db import connection

# Review related
from rest_framework.permissions import IsAuthenticated
from .serializers import ReviewSerializer, ReviewCreateSerializer, ReviewVoteSerializer
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from orders.models import Order, OrderItem
from users.models import User

from rest_framework.pagination import PageNumberPagination
from django.db import transaction
from django.db.models import Avg
from django.db.models.functions import Coalesce

import logging
logger = logging.getLogger(__name__)

# Throttling related
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from django.conf import settings

def get_cache_key(self, request, view):
        if is_throttling_disabled():
            return None  # Skipping this throttle entirely
        return super().get_cache_key(request, view)

def is_throttling_disabled():
    # Looks for the variable in your settings.py
    return getattr(settings, 'DISABLE_THROTTLING', False)

class SearchAnonThrottle(AnonRateThrottle):
    scope = 'search_anon_throttle'
    rate = "15/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)

class SearchUserThrottle(UserRateThrottle):
    scope = 'search_user_throttle'
    rate = "60/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)

class SuggestAnonThrottle(AnonRateThrottle):
    scope = 'suggest_anon_throttle'
    rate = "10/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)
    
class SuggestUserThrottle(UserRateThrottle):
    scope = 'suggest_user_throttle'
    rate = "30/minute"

    def allow_request(self, request, view):
        if is_throttling_disabled():
            return True
        return super().allow_request(request, view)


class ReviewVoteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        review_instance = get_object_or_404(Review, pk=pk)
        
        data = {
            "review": pk,
            "is_helpful": request.data.get("is_helpful")
        }

        serializer = ReviewVoteSerializer(data=data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        vote = serializer.save()

        review_instance.refresh_from_db()
        #return Response(ReviewVoteSerializer(vote).data, status=status.HTTP_200_OK)
        return Response(ReviewSerializer(review_instance).data, status=status.HTTP_200_OK)


class BookViewSet(viewsets.ReadOnlyModelViewSet):
    pagination_class = PageNumberPagination
    queryset = Book.objects.all().select_related("brand", "category").prefetch_related("authors")
    serializer_class = BookListSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_class = BookFilter
    search_fields = ["title", "description", "authors__name", "brand__name", "category__name"]
    ordering_fields = ["price", "title"]  # ✅ add "relevance"
    ordering = ["price"]

    def get_throttles(self):
        if self.action in ["list", "retrieve"]:
            return [
                SearchAnonThrottle(),
                SearchUserThrottle(),
            ]
        return super().get_throttles()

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

        #### Pagination
        page = self.paginate_queryset(queryset)
        
        # 3. Handle the paginated result
        if page is not None:
            # Serialize only the objects on the current page
            serializer = self.get_serializer(page, many=True)
            # Return the response object, including count, next, and previous links
            return self.get_paginated_response(serializer.data)
        ####
    

        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data

        if cache_key:
            cache.set(cache_key, data, timeout=300)

        return Response(data)

    # ------------------------------------------------------
    # facets() for filters
    # ------------------------------------------------------
    @action(detail=False, methods=["get"], throttle_classes=[SearchAnonThrottle, SearchUserThrottle],)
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
            .order_by("category__name")
        )
        brands = (
            qs.values("brand__id", "brand__name")
            .annotate(count=Count("id"))
            .order_by("brand__name")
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
    @action(detail=False, methods=["get"], throttle_classes=[SuggestAnonThrottle, SuggestUserThrottle])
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
    
    # ---------------------------------------
    # List reviews for a book
    # GET /books/<id>/reviews/
    # ---------------------------------------
    @action(detail=True, methods=["get"], throttle_classes=[SearchAnonThrottle, SearchUserThrottle],)
    def reviews(self, request, pk=None):
        paginated_response = None
        book = self.get_object()
        
        reviews_queryset = Review.objects.filter(book=book, approved=True).select_related("user").order_by('-helpful_count', '-created_at')
        page = self.paginate_queryset(reviews_queryset)

        if page is not None:
            reviews_data = ReviewSerializer(page, many=True).data
            paginated_response = self.get_paginated_response(reviews_data)
            data = paginated_response.data
        else:
            reviews_data = ReviewSerializer(reviews_queryset, many=True).data
            data = {"results": reviews_data}

        user = request.user

        if user.is_authenticated:
            review_exists = reviews_queryset.filter(
                user=user
            ).exists()

        if user.is_authenticated and not review_exists:
            is_eligible = OrderItem.objects.filter(
                order__user=user,         # Traverse OrderItem -> Order -> User
                book=book,                # Link to the current Book
                order__status="shipped"   # Filter Order status
            ).exists()
        else:
            is_eligible = False

        data['is_eligible_to_review'] = is_eligible
        
        return Response(data, status=status.HTTP_200_OK)

    # ---------------------------------------
    # Create a new review
    # POST /books/<id>/review/
    # ---------------------------------------
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], throttle_classes=[SearchAnonThrottle, SearchUserThrottle],)
    def submit_review(self, request, pk=None):
        book = self.get_object()
        serializer = ReviewCreateSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(book=book)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    

    # endpoint for new arrivals
    @action(detail=False, methods=["get"], throttle_classes=[SearchAnonThrottle, SearchUserThrottle],)
    def load_featured_books(self, request):
        cache_key = "books:home_collections"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)

        # Base Queryset to avoid repeating the joins
        base_qs = Book.objects.select_related("brand", "category").prefetch_related("authors")

        # 1. New Arrivals
        new_arrivals_qs = base_qs.order_by("-created_at")[:8]
        
        # 2. Best Sellers
        best_sellers_qs = base_qs.order_by("-sold_count")[:8]
        
        # 3. Top Rated (Needs the extra annotation)
        top_rated_qs = base_qs.annotate(
            avg_rating_db=Coalesce(Avg("review__rating"), Value(0.0))
        ).order_by("-avg_rating_db")[:8]

        # Serialize all three
        data = {
            "new_arrivals": BookSuggestionSerializer(new_arrivals_qs, many=True, context={"request": request}).data,
            "best_sellers": BookSuggestionSerializer(best_sellers_qs, many=True, context={"request": request}).data,
            "top_rated": BookSuggestionSerializer(top_rated_qs, many=True, context={"request": request}).data,
        }

        # Cache the entire combined object
        cache.set(cache_key, data, timeout=300)
        
        return Response(data)
    
    # # endpoint for best sellers
    # @action(detail=False, methods=["get"], throttle_classes=[SearchAnonThrottle, SearchUserThrottle],)
    # def best_sellers(self, request):
    #     cache_key = "books:best_sellers"
    #     cached = cache.get(cache_key)
    #     if cached:
    #         print("CACHED SUGGEST RESPONSE")
    #         return Response({"requests": cached})
    #     qs = (
    #         Book.objects
    #         .order_by("-sold_count")
    #         .select_related("brand", "category")
    #         .prefetch_related("authors")[:8]
    #     )

    #     serializer = BookSuggestionSerializer(
    #         qs, many=True, context={"request": request}
    #     )
    #     cache.set(cache_key, serializer.data, timeout=300)
    #     return Response(serializer.data)
    

    # # endpoint for top rated
    # @action(detail=False, methods=["get"], throttle_classes=[SearchAnonThrottle, SearchUserThrottle],)
    # def top_rated(self, request):
    #     cache_key = "books:top_rated"
    #     cached = cache.get(cache_key)
    #     if cached:
    #         print("CACHED SUGGEST RESPONSE")
    #         return Response({"requests": cached})
    #     qs = (
    #         Book.objects
    #         .annotate(avg_rating_db=Coalesce(Avg("review__rating"), Value(0.0)))
    #         .order_by("-avg_rating_db")
    #         .select_related("brand", "category")
    #         .prefetch_related("authors")[:8]
    #     )

    #     serializer = BookSuggestionSerializer(
    #         qs, many=True, context={"request": request}
    #     )
    #     cache.set(cache_key, serializer.data, timeout=300)
    #     return Response(serializer.data)



    

