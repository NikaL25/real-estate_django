from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Listing(models.Model):
    title = models.CharField(max_length=150)
    price = models.IntegerField(validators=[MinValueValidator(0)])
    num_bedrooms = models.IntegerField(validators=[MinValueValidator(0)])
    num_bathrooms = models.IntegerField(validators=[MinValueValidator(0)])
    square_footage = models.IntegerField(validators=[MinValueValidator(1)])
    address = models.CharField(max_length=100)
    image = models.ImageField(
        upload_to="listings/",
        null=True,
        blank=True
    )

    def __str__(self):
        return self.title


class Review(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.listing.title} ({self.rating}★)"


class Booking(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="bookings")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def reference_code(self):
        return f"RE-{self.created_at.strftime('%Y%m')}-{self.pk:04d}" if self.pk else "RE-NEW"

    @property
    def duration_days(self):
        if self.start_date and self.end_date:
            diff = (self.end_date - self.start_date).days
            return max(diff, 1)
        return 1

    def __str__(self):
        return f"{self.user.username} - {self.listing.title}"
