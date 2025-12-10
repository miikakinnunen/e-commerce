from rest_framework import serializers
from catalog.models import Category, Author, Brand, Book, BookAuthor


class AdminCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]


class AdminAuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "bio"]


class AdminBrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ["id", "name"]


class AdminBookSerializer(serializers.ModelSerializer):
    category = AdminCategorySerializer(read_only=True)
    brand = AdminBrandSerializer(read_only=True)
    authors = AdminAuthorSerializer(read_only=True, many=True)

    class Meta:
        model = Book
        fields = [
            "id", "title", "description", "price", "stock_quantity",
            "isbn", "image_url", "image",
            "weight_g", "height_cm", "width_cm", "depth_cm",
            "brand", "category", "authors",
        ]


class AdminBookCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Used when creating/updating books.
    Authors is handled manually because it's a ManyToMany through BookAuthor.
    """

    # brand and category are selected by id, not nested objects
    brand_id = serializers.IntegerField(required=False, allow_null=True)
    category_id = serializers.IntegerField(required=False, allow_null=True)

    # authors is a list of author IDs
    author_ids = serializers.ListSerializer(
        child=serializers.IntegerField(), required=False
    )

    class Meta:
        model = Book
        fields = [
            "title", "description", "price", "stock_quantity",
            "isbn", "image_url", "image",
            "weight_g", "height_cm", "width_cm", "depth_cm",
            "brand_id", "category_id", "author_ids",
        ]

    def create(self, validated_data):
        author_ids = validated_data.pop("author_ids", [])
        brand_id = validated_data.pop("brand_id", None)
        category_id = validated_data.pop("category_id", None)

        if brand_id:
            validated_data["brand_id"] = brand_id
        if category_id:
            validated_data["category_id"] = category_id

        book = Book.objects.create(**validated_data)

        # Assign authors (through table)
        for aid in author_ids:
            BookAuthor.objects.create(book=book, author_id=aid)

        return book

    def update(self, instance, validated_data):
        author_ids = validated_data.pop("author_ids", None)
        brand_id = validated_data.pop("brand_id", None)
        category_id = validated_data.pop("category_id", None)

        # Standard updates
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if brand_id is not None:
            instance.brand_id = brand_id

        if category_id is not None:
            instance.category_id = category_id

        instance.save()

        # Update authors if provided
        if author_ids is not None:
            instance.bookauthor_set.all().delete()
            for aid in author_ids:
                BookAuthor.objects.create(book=instance, author_id=aid)

        return instance
