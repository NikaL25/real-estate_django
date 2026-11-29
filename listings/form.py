from datetime import date
from django import forms
from django.contrib.auth.models import User
from .models import Listing, Review, Booking

INPUT_CLASSES = (
    "w-full px-4 py-2.5 rounded-xl border border-slate-200 bg-slate-50/50 "
    "text-slate-900 placeholder-slate-400 transition duration-200 "
    "focus:bg-white focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 focus:outline-none"
)


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = "__all__"
        widgets = {
            "title": forms.TextInput(attrs={
                "class": INPUT_CLASSES,
                "placeholder": "e.g. Modern Oceanfront Villa"
            }),
            "price": forms.NumberInput(attrs={
                "class": INPUT_CLASSES,
                "placeholder": "e.g. 450000"
            }),
            "num_bedrooms": forms.NumberInput(attrs={
                "class": INPUT_CLASSES,
                "placeholder": "e.g. 4"
            }),
            "num_bathrooms": forms.NumberInput(attrs={
                "class": INPUT_CLASSES,
                "placeholder": "e.g. 3"
            }),
            "square_footage": forms.NumberInput(attrs={
                "class": INPUT_CLASSES,
                "placeholder": "e.g. 2800"
            }),
            "address": forms.TextInput(attrs={
                "class": INPUT_CLASSES,
                "placeholder": "e.g. 742 Evergreen Terrace, Beverly Hills, CA"
            }),
            "image": forms.ClearableFileInput(attrs={
                "class": "w-full text-sm text-slate-600 file:mr-4 file:py-2.5 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-600 hover:file:bg-indigo-100 transition"
            }),
        }


class RegisterForm(forms.ModelForm):
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={
            "class": INPUT_CLASSES,
            "placeholder": "you@example.com (optional)"
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": INPUT_CLASSES,
            "placeholder": "Create a password"
        })
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": INPUT_CLASSES,
            "placeholder": "Confirm your password"
        })
    )

    class Meta:
        model = User
        fields = ["username", "email"]
        widgets = {
            "username": forms.TextInput(attrs={
                "class": INPUT_CLASSES,
                "placeholder": "Choose a username"
            })
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned_data


class ReviewForm(forms.ModelForm):
    RATING_CHOICES = [
        (5, "⭐⭐⭐⭐⭐ (5/5 - Exceptional)"),
        (4, "⭐⭐⭐⭐ (4/5 - Very Good)"),
        (3, "⭐⭐⭐ (3/5 - Average)"),
        (2, "⭐⭐ (2/5 - Fair)"),
        (1, "⭐ (1/5 - Poor)"),
    ]

    rating = forms.TypedChoiceField(
        choices=RATING_CHOICES,
        coerce=int,
        initial=5,
        widget=forms.Select(attrs={
            "class": INPUT_CLASSES
        })
    )
    comment = forms.CharField(
        widget=forms.Textarea(attrs={
            "class": INPUT_CLASSES,
            "rows": 3,
            "placeholder": "Share your impressions about the location, layout, or neighborhood..."
        })
    )

    class Meta:
        model = Review
        fields = ["rating", "comment"]


class BookingForm(forms.ModelForm):
    start_date = forms.DateField(
        label="Check-in / Visit Start Date",
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": INPUT_CLASSES,
            }
        )
    )
    end_date = forms.DateField(
        label="Check-out / Visit End Date",
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": INPUT_CLASSES,
            }
        )
    )
    message = forms.CharField(
        required=False,
        label="Special Requests or Notes",
        widget=forms.Textarea(
            attrs={
                "class": INPUT_CLASSES,
                "rows": 3,
                "placeholder": "Optional message for the property agent (e.g. preferred viewing time, questions)..."
            }
        )
    )

    class Meta:
        model = Booking
        fields = ["start_date", "end_date", "message"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today_str = date.today().strftime("%Y-%m-%d")
        self.fields["start_date"].widget.attrs["min"] = today_str
        self.fields["end_date"].widget.attrs["min"] = today_str

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get("start_date")
        end = cleaned_data.get("end_date")

        if start and start < date.today():
            self.add_error("start_date", "Start date cannot be in the past.")
        if end and end < date.today():
            self.add_error("end_date", "End date cannot be in the past.")
        if start and end and end < start:
            self.add_error("end_date", "End date cannot be before start date.")
        return cleaned_data

