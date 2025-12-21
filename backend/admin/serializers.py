from rest_framework import serializers
from catalog.models import Category, Author, Brand, Book, BookAuthor, Review, ReviewVote
from orders.models import Order, OrderItem, ShippingOption
from users.models import UserAddress, User
from users.serializers import UserAddressSerializer
from django.db import transaction



class AdminCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]

class AdminShippingOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingOption
        fields = ["id", "name", "description", "price", "estimated_days"]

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
    

class ShippingOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingOption
        fields = ["id", "name", "description", "price", "estimated_days"]

class OrderItemSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)
    book_image = serializers.ImageField(source="book.image", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "book", "book_title", "book_image", "quantity", "unit_price", "subtotal", "refunded_qty"]
        read_only_fields = ["unit_price", "subtotal"]

class AdminOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = UserAddressSerializer(required=False)
    shipping_option = ShippingOptionSerializer(read_only=True)
    shipping_option_id = serializers.PrimaryKeyRelatedField(
        source="shipping_option",
        queryset=ShippingOption.objects.all(),
        write_only=True,
        required=True,
    )


    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "email",
            "first_name",
            "last_name",
            "shipping_address",
            "status",
            "total",
            "items",
            "created_at",
            "shipping_option",
            "shipping_option_id",
            "tracking_number",
            "guest_uuid",
            "total_refunded",

        ]
        read_only_fields = ["total", "created_at", "user"]

class AdminOrderUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Order
        fields = ["status", "tracking_number"]

    def update(self, instance, validated_data):
        new_status = validated_data.pop("status", None)
        new_tracking_number = validated_data.pop("tracking_number", None)

        if instance.status == "refunded":
            raise serializers.ValidationError("Cannot change order that is already fully refunded.")

        with transaction.atomic():
            if new_status is not None and instance.status != "refunded":
                instance.status = new_status

            if new_tracking_number is not None:
                instance.tracking_number = new_tracking_number

            instance.save()

            return instance
        

class AdminUserAddressSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserAddress
        fields = "__all__"
        read_only_fields = ["user"]

class AdminUserSerializer(serializers.ModelSerializer):
    # This links the 'addresses' related_name from your model to this serializer
    addresses = AdminUserAddressSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = (
            "id", 
            "email", 
            "first_name", 
            "last_name", 
            "is_staff", 
            "is_2fa_enabled", 
            "date_joined",
            "addresses"  # Include the nested field here
        )
    
    def get_addresses(self, instance):
        # Sorts by is_default (True first), then by ID
        queryset = instance.addresses.all().order_by('-is_default', 'id')
        return AdminUserAddressSerializer(queryset, many=True).data
    
class AdminReviewSerializer(serializers.ModelSerializer):
    #user = serializers.StringRelatedField(read_only=True) # returns __self__
    user = serializers.CharField(source='user.id', read_only=True)
    book = serializers.CharField(source='book.title', read_only=True)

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
            "book",
            "approved"
        ]

class AdminReviewUpdateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Review
        fields = ["approved"]


class AdminBookBulkUploadSerializer(serializers.Serializer):
    title = serializers.CharField()
    description = serializers.CharField(required=False, allow_blank=True)
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = serializers.IntegerField()
    isbn = serializers.CharField(required=False, allow_blank=True)

    image_url = serializers.URLField(required=False, allow_blank=True)

    weight_g = serializers.DecimalField(max_digits=10, decimal_places=2)
    height_cm = serializers.DecimalField(max_digits=10, decimal_places=2)
    width_cm = serializers.DecimalField(max_digits=10, decimal_places=2)
    depth_cm = serializers.DecimalField(max_digits=10, decimal_places=2)

    category = serializers.CharField()
    brand = serializers.CharField()
    authors = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=False
    )

    def create(self, validated_data):
        category_name = validated_data.pop("category")
        brand_name = validated_data.pop("brand")
        author_names = validated_data.pop("authors")

        category, _ = Category.objects.get_or_create(name=category_name)
        brand, _ = Brand.objects.get_or_create(name=brand_name)

        book, _ = Book.objects.update_or_create(
            isbn=validated_data.get("isbn"),
            defaults={
                **validated_data,
                "category": category,
                "brand": brand,
            }
        )

        # reset authors to avoid duplicates
        BookAuthor.objects.filter(book=book).delete()

        for name in author_names:
            author, _ = Author.objects.get_or_create(name=name)
            BookAuthor.objects.create(book=book, author=author)

        return book
