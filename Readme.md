# 🏡 LuxeEstate — Modern Django Real Estate Platform

![LuxeEstate Branding](LuxuryRealEstateBranding.webp)

**LuxeEstate** is a full-stack real estate and property reservation platform built with **Django 5.2** and **Tailwind CSS**. Users can search and filter curated property listings, inspect property specifications, publish 5-star reviews, and book property visits or stays with an instant confirmation voucher and personal profile dashboard.

---

## ✨ Key Features

### 🔍 Discovery & Search
- **Smart Property Filtering:** Search listings by title or street address, filter by minimum bedrooms, and sort by newest, lowest/highest price, or top rating.
- **Rich Property Cards:** Responsive cards displaying pricing badges, live average star ratings, review counts, bedrooms, bathrooms, and square footage.

### 📅 Seamless Booking Flow (No Payment Gateways Required)
- **Date Validation:** Prevents selecting dates in the past or an end date earlier than the start date.
- **Interactive Confirmation Voucher (`/bookings/<id>/success/`):** Submitting **Book Now** redirects to a celebratory confirmation screen with confetti animation, a unique reservation reference code (`RE-YYYYMM-XXXX`), stay duration calculation, and an automatic countdown redirect to `/profile/`.
- **Reservation Management:** Users can view their booking vouchers or cancel reservations directly from their profile dashboard.

### ⭐ Community Reviews & Ratings
- **Unified 5-Star Rating System:** Leave ratings (1 to 5 stars) and written reviews on any property listing.
- **Optimized Aggregation:** Uses database-level `Avg` and `Count` annotations for fast rendering without N+1 queries.
- **Review Control:** Users can manage and delete their own reviews from their profile page.

### 👤 Enhanced User Profile Dashboard (`/profile/`)
- **KPI Summary Header:** Displays active bookings count, total reviews published, and average rating given.
- **Detailed Reservation Cards:** Quick links to the property page, the confirmation voucher, check-in/check-out dates, agent notes, and one-click cancellation.

### 🛠️ Property Management & Admin
- **In-App CRUD:** Authenticated users can publish new listings with photo uploads; staff/admin users can edit or delete listings directly from the property page.
- **Customized Django Admin:** Full search, filtering, and list displays for `Listing`, `Booking`, and `Review` models.

---

## 🧱 Tech Stack

- **Backend:** Python 3.10+, Django 5.2
- **Frontend:** HTML5, Tailwind CSS, Plus Jakarta Sans typography, Canvas Confetti
- **Database:** SQLite (local development) / PostgreSQL via `dj-database-url` (production)
- **Production Server & Static Assets:** Gunicorn, WhiteNoise, Pillow

---

## 📂 Project Structure

```text
real-estate/
├── listings/                   # Main application (Models, Views, Forms, Admin)
│   ├── migrations/             # Database migrations
│   ├── admin.py                # Configured ModelAdmins for Listing, Review, Booking
│   ├── form.py                 # Styled ModelForms & date/password validation
│   ├── models.py               # Listing, Review, and Booking models
│   └── views.py                # Search, CRUD, Auth, Booking & Profile views
├── real_estate/                # Project configuration
│   ├── settings.py             # Environment-aware settings (Local & Render)
│   ├── urls.py                 # URL routing
│   └── wsgi.application        # WSGI entry point
├── templates/                  # UI Templates
│   ├── auth/
│   │   ├── login.html          # Sign-in page
│   │   ├── register.html       # Registration page
│   │   └── profile.html        # User dashboard (Bookings, KPIs, Reviews)
│   ├── base.html               # Master layout, navbar, toast notifications
│   ├── booking_success.html    # Celebratory booking voucher + auto-redirect
│   ├── listing.html            # Property details, booking & review forms
│   ├── listing_create.html     # Create listing form
│   ├── listing_update.html     # Edit listing form
│   └── listings.html           # Hero banner, search/filter bar & property grid
├── build.sh                    # Render build script
├── render.yaml                 # Render Infrastructure-as-Code Blueprint
├── requirements.txt            # Python dependencies
└── manage.py                   # Django CLI utility
```

---

## 🚀 Local Setup Guide

Follow these steps to run **LuxeEstate** on your local machine:

### 1. Clone the repository

```bash
git clone https://github.com/NikaL25/real-estate_django.git
cd real-estate
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create an admin superuser (optional)

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open your browser and visit:
- **Main Application:** http://127.0.0.1:8000/
- **User Profile Dashboard:** http://127.0.0.1:8000/profile/
- **Admin Panel:** http://127.0.0.1:8000/admin/

---

## ☁️ Deploying to Render.com

This project is pre-configured for **Render.com** using both **Blueprint (1-Click Infrastructure-as-Code)** and **Manual Web Service** deployment.

### Option A: 1-Click Deployment via Render Blueprint (Recommended)

The repository includes [`render.yaml`](render.yaml) and [`build.sh`](build.sh), which automatically provision a PostgreSQL database and a Python Web Service.

1. Push your latest code (including `render.yaml`, `build.sh`, and `requirements.txt`) to your GitHub repository.
2. Make sure `build.sh` has executable permissions in Git:
   ```bash
   git update-index --chmod=+x build.sh
   git commit -m "Make build.sh executable"
   git push
   ```
3. Log in to [Render.com](https://dashboard.render.com/).
4. Click **New +** → **Blueprint**.
5. Connect your GitHub repository.
6. Render will detect `render.yaml` and show two resources to create:
   - `real-estate-db` (Free PostgreSQL Database)
   - `luxe-estate-django` (Free Python Web Service)
7. Click **Apply**. Render will build the application, run migrations, collect static files, and launch your live URL!

### Option B: Manual Step-by-Step Deployment on Render

If you prefer configuring the service manually in the Render Dashboard:

1. **Create a PostgreSQL Database (Optional, or use SQLite for quick testing):**
   - In Render Dashboard, click **New +** → **PostgreSQL**.
   - Choose the **Free** plan, create the database, and copy the **Internal Database URL**.
2. **Create a Web Service:**
   - Click **New +** → **Web Service** and connect your GitHub repository.
   - **Runtime:** `Python 3`
   - **Build Command:** `./build.sh` (or `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate`)
   - **Start Command:** `gunicorn real_estate.wsgi:application`
3. **Configure Environment Variables:**
   Under the **Environment** tab of your Web Service, add:
   - `SECRET_KEY`: *(Click "Generate" or provide a strong random string)*
   - `DEBUG`: `False`
   - `PYTHON_VERSION`: `3.12.0`
   - `DATABASE_URL`: *(Paste your Internal Database URL from step 1)*
4. Click **Deploy Web Service**.

---

## 📝 License

This project is provided for educational and portfolio purposes.
