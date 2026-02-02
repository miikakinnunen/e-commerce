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
        extra_kwargs = {
            "description": {
                "required": False,
                "allow_blank": True,
            }
        }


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


from django.db import transaction

class AdminBookCreateUpdateSerializer(serializers.ModelSerializer):
    # Use IntegerField for IDs to avoid complex nested lookups during validation
    brand = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    category = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    new_brand = serializers.CharField(write_only=True, required=False, allow_blank=True)
    
    # Using simple ListField is often cleaner for flat ID lists
    author_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )
    new_authors = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )

    class Meta:
        model = Book
        fields = [
            "title", "description", "price", "stock_quantity",
            "isbn", "image_url", "image",
            "weight_g", "height_cm", "width_cm", "depth_cm",
            "brand_id", "new_brand", "brand",  # Added 'brand'
            "category_id", "category",        # Added 'category'
            "author_ids", "new_authors", "authors"
        ]
        # Make the actual model relations read_only so they don't interfere with write_only IDs
        read_only_fields = ["brand", "category", "authors"]

    def _resolve_category(self, category_id):
        if not category_id:
            return None
        try:
            return Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise serializers.ValidationError({"category_id": "Category not found."})

    def _resolve_brand(self, brand_id, new_brand):
        if brand_id:
            try:
                return Brand.objects.get(id=brand_id)
            except Brand.DoesNotExist:
                raise serializers.ValidationError({"brand_id": "Brand not found."})
        
        if new_brand and new_brand.strip():
            brand, _ = Brand.objects.get_or_create(name=new_brand.strip())
            return brand
        return None
    
    def _resolve_authors(self, author_ids, new_authors):
        author_ids = set(author_ids or [])

        # Create new authors if provided
        for name in new_authors or []:
            if not name.strip():
                continue
            author, _ = Author.objects.get_or_create(
                name=name.strip()
            )
            author_ids.add(author.id)

        return author_ids

    @transaction.atomic
    def create(self, validated_data):
        author_ids = validated_data.pop("author_ids", [])
        new_authors = validated_data.pop("new_authors", [])
        brand_id = validated_data.pop("brand", None)
        new_brand = validated_data.pop("new_brand", None)
        category_id = validated_data.pop("category", None)

        # Resolve relations
        validated_data["brand"] = self._resolve_brand(brand_id, new_brand)
        validated_data["category"] = self._resolve_category(category_id)

        book = Book.objects.create(**validated_data)

        # Handle Authors
        resolved_author_ids = self._resolve_authors(author_ids, new_authors)
        book.authors.set(resolved_author_ids)

        return book

    @transaction.atomic
    def update(self, instance, validated_data):
        # Extract custom fields
        author_ids = validated_data.pop("author_ids", None)
        new_authors = validated_data.pop("new_authors", None)
        brand_id = validated_data.pop("brand", None)
        new_brand = validated_data.pop("new_brand", None)
        category_id = validated_data.pop("category", None)

        # Handle Brand
        if brand_id is not None or new_brand:
            instance.brand = self._resolve_brand(brand_id, new_brand)

        # Handle Category
        if category_id is not None:
            instance.category = self._resolve_category(category_id)

        # Update remaining fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()

        # Handle Authors
        if author_ids is not None or new_authors is not None:
            resolved_author_ids = self._resolve_authors(author_ids, new_authors)
            instance.authors.set(resolved_author_ids)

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
            "is_superuser", 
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
