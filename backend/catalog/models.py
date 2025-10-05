from django.db import models
from decimal import Decimal


class Author(models.Model):
    name = models.CharField(max_length=255)  # Allow duplicates (different people, same name)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=255, unique=True)  # Publisher name must be unique

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    isbn = models.CharField(max_length=20, unique=True, blank=True)  # ISBNs are unique, but may be missing
    image_url = models.URLField(blank=True)
    # added later
    image = models.ImageField(upload_to="book_images/", blank=True, null=True)

    # Structured weight/dimensions (better for calculations/shipping)
    weight_g = models.DecimalField(max_digits=10, decimal_places=2, help_text="Weight in grams")
    height_cm = models.DecimalField(max_digits=10, decimal_places=2, help_text="Height in cm")
    width_cm = models.DecimalField(max_digits=10, decimal_places=2, help_text="Width in cm")
    depth_cm = models.DecimalField(max_digits=10, decimal_places=2, help_text="Depth in cm")

    # Foreign Keys
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, related_name="books")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="books")

    # Many-to-Many with explicit through table (BOOK_AUTHORS from ERD)
    authors = models.ManyToManyField('Author', through='BookAuthor', related_name="books")

    def __str__(self):
        return self.title

    # Convenience methods for conversions
    @property
    def weight_oz(self):
        return (self.weight_g * Decimal("0.035274")).quantize(Decimal("0.01"))

    @property
    def dimensions_in(self):
        h = self.height_cm * Decimal("0.393701")
        w = self.width_cm * Decimal("0.393701")
        d = self.depth_cm * Decimal("0.393701")
        return f"{h.quantize(Decimal('0.01'))} x {w.quantize(Decimal('0.01'))} x {d.quantize(Decimal('0.01'))} in"


class BookAuthor(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('book', 'author')

    def __str__(self):
        return f"{self.book.title} by {self.author.name}"
