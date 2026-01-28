import pytest
from django.urls import reverse
from rest_framework import status
from catalog.models import Book, BookAuthor, Author, Brand, Category, Review, ReviewVote
from decimal import Decimal
from django.core.cache import cache


@pytest.mark.django_db
class TestBookViewSet:

    def test_list_books_success(self, api_client, book):
        res = api_client.get("/api/catalog/books/")

        assert res.status_code == status.HTTP_200_OK
        assert res.data["count"] == 1
        assert res.data["results"][0]["title"] == book.title

    def test_retrieve_book_success(self, api_client, book):
        res = api_client.get(f"/api/catalog/books/{book.id}/")

        assert res.status_code == status.HTTP_200_OK
        assert res.data["id"] == book.id
        assert res.data["title"] == book.title

    def test_search_books_by_title(self, api_client, book):
        res = api_client.get("/api/catalog/books/", {"search": "Test"})

        assert res.status_code == status.HTTP_200_OK
        assert res.data["count"] == 1
        assert res.data["results"][0]["title"] == book.title

    def test_order_books_by_price(self, api_client, book, category, brand, author):
        Book.objects.create(
            title="Cheaper Book",
            price="9.99",
            stock_quantity=3,
            isbn="0987654321",
            category=category,
            brand=brand,
            weight_g="500",
            height_cm="20",
            width_cm="13",
            depth_cm="3",
        ).authors.add(author)

        res = api_client.get("/api/catalog/books/", {"ordering": "price"})
        prices = [Decimal(item["price"]) for item in res.data["results"]]
        assert prices == sorted(prices) # ['9.99', '19.99']

    def test_order_by_relevance_with_search(self, api_client, book):
        res = api_client.get(
            "/api/catalog/books/",
            {"search": "testing", "ordering": "relevance"},
        )

        assert res.status_code == status.HTTP_200_OK
        assert res.data["count"] >= 1

    def test_relevance_ordering_without_search_is_safe(self, api_client, book):
        res = api_client.get(
            "/api/catalog/books/",
            {"ordering": "relevance"},
        )

        assert res.status_code == status.HTTP_200_OK
        assert res.data["count"] == 1

    def test_filter_books_by_category(self, api_client, book, category):
        res = api_client.get(
            "/api/catalog/books/",
            {"category": category.name},
        )

        assert res.status_code == status.HTTP_200_OK
        assert res.data["count"] == 1

    def test_books_are_paginated(self, api_client, book):
        res = api_client.get("/api/catalog/books/")

        assert "results" in res.data
        assert "count" in res.data
        assert "next" in res.data

    def test_books_list_allows_anonymous_access(self, api_client):
        res = api_client.get("/api/catalog/books/")
        assert res.status_code == status.HTTP_200_OK





## FACETS

@pytest.mark.django_db
class TestBookViewSetFacetsAndSuggest:

    def test_facets_basic_success(self, api_client, book, category, brand):
        res = api_client.get("/api/catalog/books/facets/")

        assert res.status_code == status.HTTP_200_OK

        assert "categories" in res.data
        assert "brands" in res.data
        #assert "price_min" in res.data
        #assert "price_max" in res.data

        #assert res.data["price_min"] <= res.data["price_max"]

    def test_facets_category_count(self, api_client, book, category):
        cache.clear()

        res = api_client.get("/api/catalog/books/facets/") 
    
        assert res.status_code == 200

        match = next(
            c for c in res.data["categories"]
            if c["category__id"] == category.id
        )

        assert match["count"] >= 1




    def test_facets_brand_count(self, api_client, book, brand):
        cache.clear()
        res = api_client.get("/api/catalog/books/facets/")
        assert res.status_code == 200
        brands = res.data["brands"]
        match = next(
            b for b in brands if b["brand__id"] == brand.id
        )

        assert match["count"] >= 1



    def test_facets_respects_category_filter(self, api_client, book, category):
        res = api_client.get(
            "/api/catalog/books/facets/",
            {"category": category.name},
        )

        assert res.status_code == status.HTTP_200_OK
        assert len(res.data["categories"]) == 1


### SUGGEST 

    def test_suggest_empty_query(self, api_client):
        res = api_client.get("/api/catalog/books/suggest/")

        assert res.status_code == status.HTTP_200_OK
        assert res.data["suggestions"] == []


    def test_suggest_by_title(self, api_client, book):
        res = api_client.get(
            "/api/catalog/books/suggest/",
            {"q": "Test"},
        )

        assert res.status_code == status.HTTP_200_OK
        assert book.title in res.data["suggestions"]


    def test_suggest_by_author(self, api_client, author):
        res = api_client.get(
            "/api/catalog/books/suggest/",
            {"q": "Author"},
        )

        assert res.status_code == status.HTTP_200_OK
        assert author.name in res.data["suggestions"]


    def test_suggest_by_brand(self, api_client, brand):
        res = api_client.get(
            "/api/catalog/books/suggest/",
            {"q": "Brand"},
        )

        assert res.status_code == status.HTTP_200_OK
        assert brand.name in res.data["suggestions"]


    def test_suggest_max_10_unique(self, api_client, book, author, brand):
        res = api_client.get(
            "/api/catalog/books/suggest/",
            {"q": "t"},
        )

        suggestions = res.data["suggestions"]

        assert len(suggestions) <= 10
        assert len(suggestions) == len(set(suggestions))


    def test_suggest_allows_anonymous_access(self, api_client):
        res = api_client.get("/api/catalog/books/suggest/", {"q": "test"})
        assert res.status_code == status.HTTP_200_OK


### REVIEW RELATED

from django.utils import timezone

@pytest.mark.django_db
class TestBookReviewsAction:

    def test_reviews_returns_only_approved_reviews(self, api_client, book, review):
        # review fixture is approved=False by default
        review.approved = True
        review.save()

        url = f"/api/catalog/books/{book.id}/reviews/"
        res = api_client.get(url)

        assert res.status_code == 200
        assert len(res.data["results"]) == 1
        assert res.data["results"][0]["id"] == review.id

    def test_reviews_excludes_unapproved_reviews(self, api_client, book, review):
        url = f"/api/catalog/books/{book.id}/reviews/"
        res = api_client.get(url)

        assert res.status_code == 200
        assert res.data["results"] == []

from orders.models import Order, OrderItem

def test_reviews_anonymous_user_not_eligible(api_client, book):
    url = f"/api/catalog/books/{book.id}/reviews/"
    res = api_client.get(url)

    assert res.status_code == 200
    assert res.data["is_eligible_to_review"] is False

def test_reviews_user_eligible_to_review(
    regular_client, regular_user, book, shipping_option
):
    order = Order.objects.create(
        user=regular_user,
        status="shipped",
        shipping_option=shipping_option,
        total=10,
        email="u@test.com",
        first_name="Test",
        last_name="User",
    )

    OrderItem.objects.create(
        order=order,
        book=book,
        quantity=1,
        unit_price=10,
    )

    url = f"/api/catalog/books/{book.id}/reviews/"
    res = regular_client.get(url)

    assert res.status_code == 200
    assert res.data["is_eligible_to_review"] is True


def test_reviews_user_not_eligible_if_already_reviewed(
    regular_client, regular_user, book
):
    Review.objects.create(
        book=book,
        user=regular_user,
        text_review="Already reviewed",
        rating=4,
        approved=True,
    )

    url = f"/api/catalog/books/{book.id}/reviews/"
    res = regular_client.get(url)

    assert res.status_code == 200
    assert res.data["is_eligible_to_review"] is False

@pytest.mark.django_db
class TestReviews:
    def test_vote_review_not_helpful_success(self, regular_client, review):
        url = f"/api/catalog/reviews/{review.id}/vote/"
        payload = {"is_helpful": False}

        res = regular_client.post(url, payload, format="json")

        assert res.status_code == 200
        review.refresh_from_db()

        assert review.helpful_count == 0
        assert review.not_helpful_count == 1


    def test_vote_review_not_helpful_success(self, regular_client, review):
        url = f"/api/catalog/reviews/{review.id}/vote/"
        payload = {"is_helpful": False}

        res = regular_client.post(url, payload, format="json")

        assert res.status_code == 200
        review.refresh_from_db()

        assert review.helpful_count == 0
        assert review.not_helpful_count == 1


    def test_toggle_review_vote(self, regular_client, review):
        url = f"/api/catalog/reviews/{review.id}/vote/"

        # First vote: helpful
        regular_client.post(url, {"is_helpful": True}, format="json")

        # Toggle to not helpful
        res = regular_client.post(url, {"is_helpful": False}, format="json")

        assert res.status_code == 200
        review.refresh_from_db()

        assert review.helpful_count == 0
        assert review.not_helpful_count == 1

    def test_user_cannot_vote_own_review(self, api_client, review):
        api_client.force_authenticate(user=review.user)

        url = f"/api/catalog/reviews/{review.id}/vote/"
        res = api_client.post(url, {"is_helpful": True}, format="json")

        assert res.status_code == 400
        assert "Cannot rate own review" in str(res.data)

    def test_cannot_vote_same_value_twice(self, regular_client, review):
        url = f"/api/catalog/reviews/{review.id}/vote/"

        # First vote
        regular_client.post(url, {"is_helpful": True}, format="json")

        # Same vote again
        res = regular_client.post(url, {"is_helpful": True}, format="json")

        assert res.status_code == 400
        assert "Already voted review as helpful" in str(res.data)


    def test_vote_missing_is_helpful_field(self, regular_client, review):
        url = f"/api/catalog/reviews/{review.id}/vote/"
        res = regular_client.post(url, {}, format="json")

        assert res.status_code == 400


    def test_vote_requires_authentication(self, api_client, review):
        url = f"/api/catalog/reviews/{review.id}/vote/"
        res = api_client.post(url, {"is_helpful": True}, format="json")

        assert res.status_code == 401
        
@pytest.mark.django_db
class TestBookSubmitReviewAction:

    def test_authenticated_user_can_submit_review(
        self, regular_client, regular_user, book
    ):
        url = f"/api/catalog/books/{book.id}/submit_review/"
        payload = {
            "text_review": "Great book!",
            "rating": 5,
        }

        res = regular_client.post(url, payload)

        assert res.status_code == status.HTTP_201_CREATED
        assert Review.objects.filter(
            book=book, user=regular_user
        ).exists()


def test_anonymous_user_cannot_submit_review(api_client, book):
    url = f"/api/catalog/books/{book.id}/submit_review/"
    payload = {
        "text_review": "No auth",
        "rating": 4,
    }

    res = api_client.post(url, payload)

    assert res.status_code == status.HTTP_401_UNAUTHORIZED


def test_submit_review_invalid_payload(
    regular_client, book
):
    url = f"/api/catalog/books/{book.id}/submit_review/"
    payload = {
        "rating": 6  # invalid
    }

    res = regular_client.post(url, payload)

    assert res.status_code == status.HTTP_400_BAD_REQUEST


#### NEW ARRIVALS / BEST SELLERS / TOP RATED

@pytest.mark.django_db
class TestFeaturedCollections:
    def test_featured_and_collections_endpoint(self, api_client, category, brand, author, regular_user):
        cache.clear()
        books = []
        for i in range(10):
            book = Book.objects.create(
                title=f"Book {i}",
                price=Decimal("10.00"),
                stock_quantity=5,
                isbn=f"ISBN{i}",
                category=category,
                brand=brand,
                created_at=timezone.now() - timezone.timedelta(days=i),
                weight_g="500",
                height_cm="20",
                width_cm="13",
                depth_cm="3",
                sold_count=f"{i}"
            )
            book.authors.add(author)
            books.append(book)
            if i == 7:
                Review.objects.create(
                book=book,
                user_id=regular_user.id,
                rating=5,
                approved=True,
            )
                book.save()
            

        url = "/api/catalog/books/load_featured_books/"
        res = api_client.get(url)

        assert res.status_code == status.HTTP_200_OK
        assert res.data["new_arrivals"][0]["title"] == "Book 9"
        assert res.data["new_arrivals"][7]["title"] == "Book 2"
        assert res.data["best_sellers"][0]["sold_count"] == 9
        assert res.data["best_sellers"][7]["sold_count"] == 2
        assert res.data["top_rated"][0]["title"] == "Book 7"

# @pytest.mark.django_db
# class TestBookCollectionsEndpoints:
#     def test_new_arrivals_returns_latest_books(self, api_client, category, brand, author):
#         cache.clear()
#         books = []
#         for i in range(10):
#             book = Book.objects.create(
#                 title=f"Book {i}",
#                 price=Decimal("10.00"),
#                 stock_quantity=5,
#                 isbn=f"ISBN{i}",
#                 category=category,
#                 brand=brand,
#                 created_at=timezone.now() - timezone.timedelta(days=i),
#                 weight_g="500",
#                 height_cm="20",
#                 width_cm="13",
#                 depth_cm="3",
#             )
#             book.authors.add(author)
#             books.append(book)

#         url = "/api/catalog/books/new_arrivals/"
#         res = api_client.get(url)

#         assert res.status_code == status.HTTP_200_OK
#         assert len(res.data) == 8

#         # view returns list lenght of 8, so first should be the last book created (9) and 
#         # at the end should be first one that fits the list of 8 (2)
#         assert res.data[0]["title"] == "Book 9"
#         assert res.data[7]["title"] == "Book 2"


#     def test_best_sellers_orders_by_sold_count(self, api_client, book, category, brand, author):
#         cache.clear()
#         book.sold_count = 1
#         book.save()

#         top_seller = Book.objects.create(
#             title="Top Seller",
#             price=Decimal("20.00"),
#             stock_quantity=5,
#             isbn="TOPSELLER",
#             category=category,
#             brand=brand,
#             sold_count=50,
#             weight_g="500",
#             height_cm="20",
#             width_cm="13",
#             depth_cm="3",
#         )
#         top_seller.authors.add(author)

#         url = "/api/catalog/books/best_sellers/"
#         res = api_client.get(url)

#         assert res.status_code == status.HTTP_200_OK
#         assert res.data[0]["title"] == "Top Seller"


#     def test_top_rated_orders_by_average_rating(self, api_client, book, category, brand, author, regular_user):
#         cache.clear()
#         Review.objects.create(
#             book=book,
#             user_id=regular_user.id,
#             rating=5,
#             approved=True,
#         )

#         lower_rated_book = Book.objects.create(
#             title="Low Rated",
#             price=Decimal("15.00"),
#             stock_quantity=5,
#             isbn="LOWRATED",
#             category=category,
#             brand=brand,
#             weight_g="500",
#             height_cm="20",
#             width_cm="13",
#             depth_cm="3",
#         )
#         lower_rated_book.authors.add(author)

#         Review.objects.create(
#             book=lower_rated_book,
#             user_id=regular_user.id,
#             rating=2,
#             approved=True,
#         )

#         url = "/api/catalog/books/top_rated/"
#         res = api_client.get(url)

#         assert res.status_code == status.HTTP_200_OK
#         assert res.data[0]["title"] == book.title
