from rest_framework import serializers
from .models import Book, Author, Brand, Category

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
            "weight_g", "weight_oz", "height_cm", "width_cm", "depth_cm", "dimensions_in",
        )

    def get_image(self, obj):
        request = self.context.get("request")
        if obj.image and hasattr(obj.image, "url"):
            return request.build_absolute_uri(obj.image.url)
        return None
    
    def get_title(self, obj):
        return _get_title(obj)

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
        )


    def get_image(self, obj):

        request = self.context.get("request")
        if obj.image and hasattr(obj.image, "url"):
            return request.build_absolute_uri(obj.image.url)
        return None
