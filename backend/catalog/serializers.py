from rest_framework import serializers
from .models import Book, Author, Brand, Category, Review, ReviewVote
from users.models import User
from django.db import transaction
from django.db.models import F

# Small defensive helper: use title if present else name
def _get_title(obj):
    return getattr(obj, "title", None) or getattr(obj, "name", None)

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ("id", "name")

class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ("id", "name")

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name")

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name")

class BookListSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    authors = AuthorSerializer(many=True, read_only=True)
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    weight_oz = serializers.SerializerMethodField()
    dimensions_in = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()

    class Meta:
        model = Book
        # include "title" even if your model uses "name" (get_title handles it)
        fields = (
            "id", "title", "description", "price", "stock_quantity", "isbn",
            "image_url", "brand", "category", "authors", "image", "images",
            "weight_g", "weight_oz", "height_cm", "width_cm", "depth_cm", "dimensions_in", "avg_rating",
        )


    def get_images(self, obj):
            request = self.context.get("request")

            if not obj.image:
                return None

            def abs_url(url):
                return request.build_absolute_uri(url) if request else url

            return {
                "thumbnail": abs_url(obj.image_thumb.url),
                "medium": abs_url(obj.image_medium.url),
                "large": abs_url(obj.image_large.url),
            }      

    # def get_image(self, obj):
    #     request = self.context.get("request")
    #     if obj.image and hasattr(obj.image, "url"):
    #         return request.build_absolute_uri(obj.image.url)
    #     return None
    
    def get_title(self, obj):
        return _get_title(obj)


    #these probably redundant as model already has call properties
    def get_weight_oz(self, obj):
        # model property weight_oz should exist; fallback if not
        return getattr(obj, "weight_oz", None)

    def get_dimensions_in(self, obj):
        return getattr(obj, "dimensions_in", None)
    

class BookSuggestionSerializer(serializers.ModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    images = serializers.SerializerMethodField()
    

    #image = serializers.SerializerMethodField() 
    
    class Meta:
        model = Book
        fields = (
            "id", 
            "title", 
            "price", 
            "images",
            "authors",
            "avg_rating",
            "sold_count",
            "image_url",
            
        )


    def get_images(self, obj):
        request = self.context.get("request")
        print("PRINTING IMAGES")

        if not obj.image:
            return None

        def abs_url(url):
            return request.build_absolute_uri(url) if request else url

        return {
            "thumbnail": abs_url(obj.image_thumb.url),
            "medium": abs_url(obj.image_medium.url),
            "large": abs_url(obj.image_large.url),
            "original": abs_url(obj.image.url),
        }

    def get_avg_rating(self, obj):
        """
        Prefer DB-annotated value if present, fallback to model property
        """
        value = getattr(obj, "avg_rating_db", None)
        if value is None:
            return obj.avg_rating
        return round(value or 0, 2)
    
class ReviewSerializer(serializers.ModelSerializer):
    #user = serializers.StringRelatedField(read_only=True) # returns __self__
    user = serializers.CharField(source='user.first_name', read_only=True) # should return first name

    class Meta:
        model = Review
        fields = [
            "id",
            "user",
            "text_review",
            "rating",
            "helpful_count",
            "not_helpful_count",
            "created_at",
        ]


class ReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["book", "text_review", "rating"]
        read_only_fields = ["book"]

    def create(self, validated_data):
        # Attach current user
        request = self.context["request"]
        validated_data["user"] = request.user
        return super().create(validated_data)
    

class ReviewVoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewVote
        fields = ["id", "review", "user", "is_helpful"]
        read_only_fields = ["user"]

    def create(self, validated_data):
        request_user = self.context["request"].user
        validated_data["user"] = request_user

        review = validated_data["review"]
        is_helpful = validated_data["is_helpful"]

        if request_user.id is review.user_id:
            raise serializers.ValidationError("Cannot rate own review.")
        
        # if previous vote already exists
        existing_vote = ReviewVote.objects.filter(
            review=review, user=request_user
        ).first()

        with transaction.atomic():
            if existing_vote:
                # 1. Update/Toggle Existing Vote
                if existing_vote.is_helpful != is_helpful:
                    # Update counters using F() expressions for atomicity
                    if is_helpful:
                        # Toggle: Old was Not Helpful, New is Helpful
                        review.helpful_count = F('helpful_count') + 1
                        review.not_helpful_count = F('not_helpful_count') - 1
                    else:
                        # Toggle: Old was Helpful, New is Not Helpful
                        review.helpful_count = F('helpful_count') - 1
                        review.not_helpful_count = F('not_helpful_count') + 1
                        
                    # Save the atomic counter changes to the Review
                    review.save(update_fields=['helpful_count', 'not_helpful_count'])

                    # Update the vote record regardless of counter changes
                    existing_vote.is_helpful = is_helpful
                    existing_vote.save(update_fields=['is_helpful'])
                    
                    return existing_vote
                
                else: 
                    if is_helpful:
                        raise serializers.ValidationError("Already voted review as helpful")
                    else:
                        raise serializers.ValidationError("Already voted as not helpful")

            else:
                # 2. New Vote
                
                # Update counters using F() expressions for atomicity
                if is_helpful:
                    review.helpful_count = F('helpful_count') + 1
                else:
                    review.not_helpful_count = F('not_helpful_count') + 1
                
                # Save the atomic counter changes to the Review
                review.save(update_fields=['helpful_count', 'not_helpful_count'])
                
                # Create the new ReviewVote record
                return super().create(validated_data)

