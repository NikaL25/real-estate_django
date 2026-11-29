from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from .models import Listing, Booking, Review
from .form import ListingForm, RegisterForm, ReviewForm, BookingForm


# -------------------
# LISTINGS
# -------------------

def listing_list(request):
    listings = Listing.objects.annotate(
        avg_rating=Avg("reviews__rating"),
        review_count=Count("reviews")
    )

    q = request.GET.get("q", "").strip()
    bedrooms = request.GET.get("bedrooms", "").strip()
    max_price = request.GET.get("max_price", "").strip()
    sort = request.GET.get("sort", "newest").strip()

    if q:
        listings = listings.filter(
            Q(title__icontains=q) | Q(address__icontains=q)
        )

    if bedrooms and bedrooms.isdigit():
        listings = listings.filter(num_bedrooms__gte=int(bedrooms))

    if max_price and max_price.isdigit():
        listings = listings.filter(price__lte=int(max_price))

    if sort == "price_asc":
        listings = listings.order_by("price")
    elif sort == "price_desc":
        listings = listings.order_by("-price")
    elif sort == "rating":
        listings = listings.order_by("-avg_rating", "-id")
    else:
        listings = listings.order_by("-id")

    context = {
        "listings": listings,
        "stars": range(1, 6),
        "q": q,
        "selected_bedrooms": bedrooms,
        "max_price": max_price,
        "selected_sort": sort,
        "total_count": Listing.objects.count(),
    }
    return render(request, "listings.html", context)


def listing_detail(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    reviews = listing.reviews.select_related("user").all()
    avg_rating = reviews.aggregate(Avg("rating"))["rating__avg"] if reviews else None

    review_form = ReviewForm() if request.user.is_authenticated else None
    booking_form = BookingForm() if request.user.is_authenticated else None

    context = {
        "listing": listing,
        "reviews": reviews,
        "avg_rating": avg_rating,
        "review_form": review_form,
        "booking_form": booking_form,
        "stars": range(1, 6),
    }
    return render(request, "listing.html", context)


@login_required
def listing_create(request):
    form = ListingForm()

    if request.method == "POST":
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save()
            messages.success(request, f'Property "{listing.title}" has been created!')
            return redirect("listing_detail", pk=listing.pk)

    return render(request, "listing_create.html", {"form": form})


@login_required
def listing_update(request, pk):
    listing = get_object_or_404(Listing, pk=pk)

    if request.method == "POST":
        form = ListingForm(
            request.POST,
            request.FILES,
            instance=listing
        )

        if form.is_valid():
            form.save()
            messages.success(request, f'Changes to "{listing.title}" have been saved.')
            return redirect("listing_detail", pk=listing.pk)
    else:
        form = ListingForm(instance=listing)

    return render(
        request,
        "listing_update.html",
        {
            "form": form,
            "listing": listing,
        }
    )


@login_required
def listing_delete(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    title = listing.title
    listing.delete()
    messages.info(request, f'Listing "{title}" was removed.')
    return redirect("listings")


# -------------------
# AUTH
# -------------------

def register_view(request):
    if request.user.is_authenticated:
        return redirect("listings")

    form = RegisterForm()

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()
            login(request, user)
            messages.success(request, f"Welcome to LuxeEstate, {user.username}!")
            return redirect("listings")

    return render(request, "auth/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("listings")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get("next") or "listings"
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password. Please try again.")

    return render(request, "auth/login.html")


def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("listings")


# -------------------
# REVIEWS & BOOKINGS
# -------------------

@login_required
def add_review(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.listing = listing
            review.save()
            messages.success(request, "Thank you! Your review has been published.")
            return redirect("listing_detail", pk=pk)
        else:
            reviews = listing.reviews.select_related("user").all()
            avg_rating = reviews.aggregate(Avg("rating"))["rating__avg"] if reviews else None
            messages.error(request, "Please fix the errors in your review.")
            return render(request, "listing.html", {
                "listing": listing,
                "reviews": reviews,
                "avg_rating": avg_rating,
                "review_form": form,
                "booking_form": BookingForm(),
                "stars": range(1, 6),
            })

    return redirect("listing_detail", pk=pk)


@login_required
def book_listing(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.listing = listing
            booking.save()
            return redirect("booking_success", booking_id=booking.pk)
        else:
            reviews = listing.reviews.select_related("user").all()
            avg_rating = reviews.aggregate(Avg("rating"))["rating__avg"] if reviews else None
            messages.error(request, "Could not complete booking. Please check your selected dates.")
            return render(request, "listing.html", {
                "listing": listing,
                "reviews": reviews,
                "avg_rating": avg_rating,
                "review_form": ReviewForm(),
                "booking_form": form,
                "stars": range(1, 6),
            })

    return redirect("listing_detail", pk=pk)


@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(
        Booking.objects.select_related("listing", "user"),
        pk=booking_id,
        user=request.user
    )
    return render(request, "booking_success.html", {
        "booking": booking,
        "listing": booking.listing,
    })


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    if request.method == "POST":
        title = booking.listing.title
        booking.delete()
        messages.info(request, f'Your reservation for "{title}" has been cancelled.')
    return redirect("profile")


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, pk=review_id, user=request.user)
    if request.method == "POST":
        review.delete()
        messages.info(request, "Your review has been deleted.")
    return redirect("profile")


@login_required
def profile_view(request):
    user = request.user
    bookings = Booking.objects.filter(user=user).select_related("listing").order_by("-created_at")
    reviews = Review.objects.filter(user=user).select_related("listing").order_by("-created_at")
    avg_user_rating = reviews.aggregate(Avg("rating"))["rating__avg"] if reviews else None

    return render(request, "auth/profile.html", {
        "bookings": bookings,
        "reviews": reviews,
        "avg_user_rating": avg_user_rating,
        "stars": range(1, 6),
    })

