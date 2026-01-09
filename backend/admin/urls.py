from django.urls import path
from .views import (
    AdminCategoryListCreateView, AdminCategoryDetailView,
    AdminAuthorListCreateView, AdminAuthorDetailView,
    AdminBrandListCreateView, AdminBrandDetailView,
    AdminBookListCreateView, AdminBookDetailView,
    AdminOrderView, AdminOrderCancelView, AdminOrderCancelItemsView,
    AdminUserListView, AdminUserDetailView,
    AdminShippingListCreateView, AdminShippingOptionDetailView,
    AdminReviewListView, AdminReviewUpdateDestroyView,
    AdminBookBulkUploadView, ContactSupportView
)

urlpatterns = [
    path("categories/", AdminCategoryListCreateView.as_view()),
    path("categories/<int:pk>/", AdminCategoryDetailView.as_view()),

    path("authors/", AdminAuthorListCreateView.as_view()),
    path("authors/<int:pk>/", AdminAuthorDetailView.as_view()),

    path("brands/", AdminBrandListCreateView.as_view()),
    path("brands/<int:pk>/", AdminBrandDetailView.as_view()),

    path("books/", AdminBookListCreateView.as_view()),
    path("books/<int:pk>/", AdminBookDetailView.as_view()),

    path("orders/<int:pk>/", AdminOrderView.as_view()),
    path("orders/<int:pk>/cancel/", AdminOrderCancelView.as_view()),
    path("orders/<int:pk>/cancel-items/", AdminOrderCancelItemsView.as_view()),

    path("users/", AdminUserListView.as_view()),
    path("users/<int:pk>/", AdminUserDetailView.as_view()),

    path("shipping-options/", AdminShippingListCreateView.as_view()),
    path("shipping-options/<int:pk>/", AdminShippingOptionDetailView.as_view()),
    
    path("reviews/", AdminReviewListView.as_view()),
    path("reviews/<int:pk>/", AdminReviewUpdateDestroyView.as_view()),

    path("bulk-upload/", AdminBookBulkUploadView.as_view()),

    path("contact/", ContactSupportView.as_view()),
]
