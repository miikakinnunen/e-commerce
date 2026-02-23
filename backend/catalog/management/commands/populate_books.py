# catalog/management/commands/populate_books.py
from django.core.management.base import BaseCommand
from catalog.models import Book, Author, Category, Brand, BookAuthor, Review
from ._initial_data import BOOKS_DATA
from users.models import User
import os
import random

class Command(BaseCommand):
    help = "Populate the database with initial book data"

    def handle(self, *args, **options):
        admin_user = User.objects.filter(is_superuser=True).first()
        admin_user.first_name = "Miika"
        admin_user.save()
        for entry in BOOKS_DATA:
            # Get or create Category
            category, _ = Category.objects.get_or_create(name=entry["category_name"])
            
            # Get or create Brand
            brand, _ = Brand.objects.get_or_create(name=entry["brand_name"])

            random_sold_count = random.randint(0, 100)
            book_defaults = {
                "description": entry["description"],
                "price": entry["price"],
                "stock_quantity": entry["stock_quantity"],
                "sold_count": random_sold_count,
                #"image_url": entry["image_url"],
                "weight_g": entry["weight_g"],
                "height_cm": entry["height_cm"],
                "width_cm": entry["width_cm"],
                "depth_cm": entry["depth_cm"],
                "category": category,
                "brand": brand,
            }

            image = entry.get("image")

            if image:
                path = os.path.join("book_images", image)
                book_defaults["image"] = path

            # Create the Book
            book, created = Book.objects.get_or_create(
                title=entry["name"],
                isbn=entry["isbn"],
                defaults=book_defaults,
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f"Added book: {book.title}"))
            else:
                self.stdout.write(self.style.WARNING(f"Book already exists: {book.title}"))

            # Handle authors (Many-to-Many through BookAuthor)
            for author_name in entry["author_name"]:
                author, _ = Author.objects.get_or_create(name=author_name)
                BookAuthor.objects.get_or_create(book=book, author=author)

            if admin_user and "review" in entry:
                review = entry["review"]
                Review.objects.get_or_create(
                    book=book,
                    user=admin_user,
                    rating=review["rating"],
                    text_review=review["text_review"],
                    approved=True,
                )
