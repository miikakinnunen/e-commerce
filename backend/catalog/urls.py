from rest_framework.routers import DefaultRouter
from .views import BookViewSet, ReviewVoteView
from django.urls import path

router = DefaultRouter()
router.register(r"books", BookViewSet, basename="book")

urlpatterns = router.urls + [
    path("reviews/<int:pk>/vote/", ReviewVoteView.as_view(), name="review-vote"),
]
