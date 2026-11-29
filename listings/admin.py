from django.contrib import admin
from .models import Listing, Review, Booking


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "num_bedrooms", "num_bathrooms", "square_footage", "address")
    search_fields = ("title", "address")
    list_filter = ("num_bedrooms", "num_bathrooms")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("listing", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("listing__title", "user__username", "comment")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("listing", "user", "start_date", "end_date", "created_at")
    list_filter = ("start_date", "created_at")
    search_fields = ("listing__title", "user__username", "message")
