from rest_framework import serializers
from .models import Book, Author, Brand, Category, Review
from users.models import User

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

    class Meta:
        model = Book
        # include "title" even if your model uses "name" (get_title handles it)
        fields = (
            "id", "title", "description", "price", "stock_quantity", "isbn",
            "image_url", "brand", "category", "authors", "image",
            "weight_g", "weight_oz", "height_cm", "width_cm", "depth_cm", "dimensions_in", "avg_rating",
        )

    def get_image(self, obj):
        request = self.context.get("request")
        if obj.image and hasattr(obj.image, "url"):
            return request.build_absolute_uri(obj.image.url)
        return None
    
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
    

    image = serializers.SerializerMethodField() 
    
    class Meta:
        model = Book
        fields = (
            "id", 
            "title", 
            "price", 
            "image",
            "authors",
            "avg_rating",
        )


    def get_image(self, obj):

        request = self.context.get("request")
        if obj.image and hasattr(obj.image, "url"):
            return request.build_absolute_uri(obj.image.url)
        return None
    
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
            "helpful",
            "not_helpful",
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

