from django.db import models
from decimal import Decimal
from users.models import User

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg

from imagekit.models import ImageSpecField
from imagekit.processors import ResizeToFill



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
    isbn = models.CharField(max_length=20, unique=True, blank=True, null=True)  # ISBNs are unique, but may be missing
    image_url = models.URLField(blank=True, null=True)
    # added later
    image = models.ImageField(upload_to="book_images/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Generated sizes
    image_thumb = ImageSpecField(
        source="image",
        processors=[ResizeToFill(200, 300)],
        format="JPEG",
        options={"quality": 80},
    )

    image_medium = ImageSpecField(
        source="image",
        processors=[ResizeToFill(600, 900)],
        format="JPEG",
        options={"quality": 85},
    )

    image_large = ImageSpecField(
        source="image",
        processors=[ResizeToFill(1200, 1800)],
        format="JPEG",
        options={"quality": 90},
    )
    sold_count = models.PositiveIntegerField(default=0)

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

    @property
    def avg_rating(self) -> Decimal:
        # Use .aggregate() with Avg to calculate the average rating in the database
        avg_result = self.review_set.aggregate(
            avg_rating=Avg('rating')
        )
        
        # Extract the average rating. Use Decimal(0) if no reviews exist (result is None).
        avg = avg_result['avg_rating']
        
        if avg is None:
            return Decimal(0)
        
        # Convert the float result from Avg to Decimal, quantizing to two decimal places
        return Decimal(avg).quantize(Decimal("0.01"))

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
    
class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text_review = models.TextField()
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    helpful_count = models.PositiveIntegerField(default=0)
    not_helpful_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=True)

    class Meta:
        # Prevents a user from reviewing the same book twice
        unique_together = ('book', 'user')
    
    def __str__(self):
        return f"Review for {self.book.title} by {self.user.username}"
    

class ReviewVote(models.Model):
    review = models.ForeignKey(
        'Review', 
        on_delete=models.CASCADE, 
        related_name='votes' # Access votes from a review: review.votes.all()
    )
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE
    )
    
    is_helpful = models.BooleanField(default=True) 
    

    class Meta:
        unique_together = ('review', 'user')

    def __str__(self):
        vote_type = "Helpful" if self.is_helpful else "Not Helpful"
        return f"{self.user.username} voted '{vote_type}' on Review ID {self.review.id}"
