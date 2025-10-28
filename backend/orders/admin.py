from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import ShippingOption

@admin.register(ShippingOption)
class ShippingOptionAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'estimated_days')
    # You can add other configurations here