# CampusSource — Complete Project Study Guide

This guide covers everything you need to know to understand, explain, and present the **CampusSource** Django project (for learning, project submission, or viva/interview preparation).

---

## 1. Project Overview & Tech Stack

**What this project is:**  
A role-based web application for **CampusSource** that allows students to browse campus facilities (computer labs, Mac labs, electronics labs, seminar halls, auditoriums, DSW rooms, conference rooms, project rooms), check slot availability, and submit booking requests with supporting documents. DSW/Admin users review, approve, or reject student registrations and facility bookings.

**Tech Stack (from `campussource/settings.py`):**
- **Language:** Python
- **Web Framework:** Django (`campussource`)
- **Database:** SQLite3 (`db.sqlite3`) via Django ORM
- **Form Styling:** `crispy_forms` + `crispy_bootstrap5` (Bootstrap 5)
- **Authentication:** Django Auth with a custom user model (`AUTH_USER_MODEL = 'accounts.CustomUser'`)
- **Email:** Django's `console.EmailBackend` in development (prints emails to terminal; configurable for SMTP in production)
- **Timezone:** `Asia/Kolkata` (`USE_TZ = True`)

---

## 2. How Django Works: The MTV Pattern

Django follows the **MTV (Model – Template – View)** pattern:

1. **Model (`models.py`)**: Defines the database tables and fields in Python. Django's **ORM (Object-Relational Mapper)** converts Python classes into SQL tables.
2. **Template (`templates/*.html`)**: The HTML user interface with Django Template Language (`{{ variable }}`, `{% for %}`, `{% if %}`, `{% url %}`).
3. **View (`views.py`)**: The Python logic that receives an HTTP request, checks permissions, queries Models, processes Forms, and returns a rendered Template (or redirect/JSON).
4. **URLs (`urls.py`)**: Maps incoming browser URLs to the right View function.

**Request-to-Response Flow:**
```text
Browser Request (e.g. GET /facilities/)
  └─► campussource/urls.py (root router)
        └─► bookings/urls.py (app router)
              └─► bookings/views.py -> facility_list(request)
                    ├─► bookings/models.py -> Facility.objects.filter(...)
                    └─► templates/bookings/facility_list.html
                          └─► HTML Response sent back to Browser
```

---

## 3. Project Folder & File Structure

```text
EDUREV DJANGO/
├── manage.py                         # CLI entry point (runserver, migrate, shell, etc.)
├── db.sqlite3                        # SQLite database file
├── campussource/                      # Main project configuration package
│   ├── settings.py                   # Apps, DB, templates, static/media paths, auth, email
│   ├── urls.py                       # Root URL dispatcher (/admin/, /, /accounts/)
│   ├── wsgi.py / asgi.py             # Server entry points for deployment
├── accounts/                         # App 1: Users, login, registration, profile, approval
│   ├── models.py                     # CustomUser model
│   ├── forms.py                      # Student/Admin registration, login, profile forms
│   ├── views.py                      # Auth & student approval views
│   ├── urls.py                       # /accounts/* routes
│   └── admin.py                      # CustomUser admin configuration
├── bookings/                         # App 2: Facilities, bookings, documents, announcements
│   ├── models.py                     # Facility, TimeSlot, Booking, BookingDocument, Announcement
│   ├── forms.py                      # BookingForm, BookingDocumentForm, BookingReviewForm, FacilityForm
│   ├── views.py                      # Dashboards, facility CRUD, booking workflow, slot API
│   ├── urls.py                       # Facility, booking, dashboard, and API routes
│   ├── emails.py                     # Email notification helper functions
│   ├── admin.py                      # Facility, Booking, Announcement admin configuration
│   └── management/commands/
│       └── seed_facilities.py        # Custom command to populate 17 sample facilities
├── templates/                        # HTML templates
│   ├── base.html                     # Master layout (navbar, messages, footer)
│   ├── accounts/                     # login, student_register, admin_register, profile
│   └── bookings/                     # home, dashboards, facility pages, booking pages
├── static/                           # Static CSS, JS, images
└── media/                            # Uploaded files (profile_pics/, facilities/, booking_documents/)
```

---

## 4. Database Models (`models.py`)

### 4.1 `accounts/models.py`

#### `CustomUser(AbstractUser)`
Extends Django's built-in `AbstractUser` (which already provides `username`, `password`, `email`, `first_name`, `last_name`, `is_staff`, `is_superuser`).

| Field | Purpose |
|-------|---------|
| `role` | `'student'` or `'admin'` (default `'student'`) |
| `registration_number` | Unique campus registration number (nullable) |
| `phone_number`, `department`, `program`, `year_of_study` | Student/staff profile info |
| `profile_picture` | `ImageField` uploaded to `profile_pics/` |
| `is_approved` | `BooleanField(default=False)` — students must be approved by an admin before booking |
| `created_at` | Auto timestamp |

**Helper Properties:**
- `is_admin_user`: Returns `True` if `self.role == 'admin' or self.is_staff`.
- `is_student_user`: Returns `True` if `self.role == 'student'`.

---

### 4.2 `bookings/models.py`

#### 1. `Facility`
Represents a bookable campus resource.
- **Types (`FACILITY_TYPES`)**: `computer_lab`, `mac_lab`, `electronics_lab`, `seminar_hall`, `auditorium`, `dsw_room`, `conference_room`, `project_room`.
- **Blocks (`BLOCK_CHOICES`)**: `Block-1` through `Block-10`, `Shanti-Devi`, `UniPro`, `Auditorium`, `DSW`, `Main-Block`.
- **Key Fields**: `name`, `facility_type`, `block`, `floor`, `room_number`, `capacity` (default `30`), `description`, `amenities` (comma-separated string), `image` (`facilities/`), `is_available` (`True`), `booking_advance_days` (default `7`).
- **Helpers**:
  - `get_amenities_list()`: Splits comma-separated `amenities` into a clean Python list.
  - `facility_type_icon`: Property returning a Font Awesome icon class name based on `facility_type`.

#### 2. `TimeSlot`
- Linked to `Facility` via `ForeignKey` (`related_name='time_slots'`).
- Fields: `start_time`, `end_time`, `label` (e.g., Morning, Afternoon).

#### 3. `Booking`
Represents a student's reservation request.
- **Relationships**:
  - `student` → `ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')`
  - `facility` → `ForeignKey(Facility, on_delete=models.CASCADE, related_name='bookings')`
- **Time & Purpose**: `booking_date`, `start_time`, `end_time`, `purpose` (`PURPOSE_CHOICES`), `purpose_description`, `expected_attendees`, `club_name`, `event_name`.
- **Status (`STATUS_CHOICES`)**: `pending` (default), `approved`, `rejected`, `cancelled`, `completed`.
- **Admin Feedback**: `admin_remarks`.
- **Helpers**:
  - `is_upcoming`: `True` if `booking_date >= today` and `status == 'approved'`.
  - `status_color`: Maps status to Bootstrap badge colors (`warning`, `success`, `danger`, `secondary`, `info`).

#### 4. `BookingDocument`
Stores uploaded proof files attached to a booking.
- `booking` → `ForeignKey(Booking, on_delete=models.CASCADE, related_name='documents')`
- `doc_type` (`DOC_TYPES`): `portfolio`, `enrollment`, `undertaking`, `supporting`.
- `document`: `FileField(upload_to='booking_documents/')`
- `description`: Short note.

#### 5. `Announcement`
Stores DSW announcements shown on the home page and dashboards.
- Fields: `title`, `content`, `created_by` (`ForeignKey` to `CustomUser`, `SET_NULL`), `is_active`, `created_at`.

---

## 5. URL Routing (`urls.py`)

`campussource/urls.py` delegates requests using `include()`:
- `admin/` → Django Admin Panel
- `''` → `bookings/urls.py`
- `accounts/` → `accounts/urls.py`

### `accounts/urls.py`
| URL | View | Purpose |
|-----|------|---------|
| `/accounts/login/` | `login_view` | Log in (blocks unapproved students) |
| `/accounts/logout/` | `logout_view` | Log out and redirect to `home` |
| `/accounts/register/student/` | `student_register` | Student signup (`is_approved=False`) |
| `/accounts/register/admin/` | `admin_register` | Admin signup (requires secret code) |
| `/accounts/profile/` | `profile_view` | Update user profile & picture |
| `/accounts/approve/<user_id>/` | `approve_student` | Admin approves student account |
| `/accounts/reject/<user_id>/` | `reject_student` | Admin rejects/deletes student account |

### `bookings/urls.py`
| URL | View | Purpose |
|-----|------|---------|
| `/` | `home` | Public landing page with featured facilities & announcements |
| `/dashboard/` | `dashboard` | Redirects to `admin_dashboard` or `student_dashboard` |
| `/dashboard/student/` | `student_dashboard` | Student stats & recent bookings |
| `/dashboard/admin/` | `admin_dashboard` | Admin stats, pending bookings, pending students |
| `/facilities/` | `facility_list` | Browse & filter facilities by type, block, search |
| `/facilities/<pk>/` | `facility_detail` | Facility info, upcoming bookings, availability checker |
| `/facilities/manage/` | `manage_facilities` | Admin list of all facilities |
| `/facilities/add/` | `add_facility` | Admin adds a new facility |
| `/facilities/<pk>/edit/` | `edit_facility` | Admin edits a facility |
| `/facilities/<pk>/delete/` | `delete_facility` | Admin deletes a facility (with confirmation) |
| `/book/<facility_pk>/` | `create_booking` | Approved student creates booking + uploads documents |
| `/bookings/` | `my_bookings` | Student's booking list with status filter |
| `/bookings/<pk>/` | `booking_detail` | Detailed view of a booking and its documents |
| `/bookings/<pk>/cancel/` | `cancel_booking` | Student cancels a pending/approved booking |
| `/admin-bookings/` | `admin_booking_list` | Admin filters/searches all bookings |
| `/admin-bookings/<pk>/review/` | `review_booking` | Admin approves/rejects booking with remarks |
| `/announcements/add/` | `add_announcement` | Admin posts a new announcement |
| `/api/booked-slots/<facility_pk>/` | `get_booked_slots` | JSON API returning booked slots for a date |

---

## 6. Forms & Validation (`forms.py`)

### `accounts/forms.py`
- **`StudentRegistrationForm`**: Extends `UserCreationForm`. Sets `user.role = 'student'` and `user.is_approved = False`.
- **`AdminRegistrationForm`**: Extends `UserCreationForm`. Validates `admin_code` against `ADMIN_SECRET_CODE = 'CS-ADMIN-2026'`. Sets `role = 'admin'`, `is_staff = True`, `is_approved = True`.
- **`CustomLoginForm`**: Extends `AuthenticationForm` with Bootstrap styling.
- **`ProfileUpdateForm`**: Updates `first_name`, `last_name`, `email`, `phone_number`, `department`, `program`, `year_of_study`, `profile_picture`.

### `bookings/forms.py`
- **`BookingForm`**:
  - When initialized with a `facility`, sets `facility` as a `HiddenInput` with `initial = facility.pk`.
  - **`clean()` validation logic**:
    1. Checks `start_time < end_time`.
    2. Checks `booking_date > today` (future date required).
    3. **Conflict Detection**: Queries `Booking` for the same `facility` and `booking_date` with `status__in=['pending', 'approved']`, excluding non-overlapping intervals (`start_time__gte=end_time` or `end_time__lte=start_time`). If any remain, raises `ValidationError`.
- **`BookingDocumentForm`**: Handles `doc_type`, `document`, `description`.
- **`BookingReviewForm`**: Lets admin choose `status` (`approved` or `rejected`) and add `admin_remarks`.
- **`FacilityForm`**: Admin form for creating/editing `Facility` records.

---

## 7. Email Notifications (`bookings/emails.py`)

All email helpers wrap `django.core.mail.send_mail(..., fail_silently=True)` inside a `try/except` block so email errors never break user requests:

1. `send_registration_received(student)` — sent when a student registers (`accounts/views.py`)
2. `send_account_approved(student)` — sent when admin approves a student (`accounts/views.py`)
3. `send_booking_submitted(booking)` — sent to student on booking submission (`bookings/views.py`)
4. `send_new_booking_to_admin(booking, admin_emails)` — sent to active admins on new booking (`bookings/views.py`)
5. `send_booking_approved(booking)` — sent to student when approved (`bookings/views.py`)
6. `send_booking_rejected(booking)` — sent to student when rejected (`bookings/views.py`)
7. `send_booking_cancelled(booking)` — sent to student when cancelled (`bookings/views.py`)

---

## 8. Key Templates & Frontend Features

- **`templates/base.html`**: Shared navbar, Bootstrap 5, Font Awesome icons, and Django `messages` alerts. All other templates inherit from it via `{% extends 'base.html' %}`.
- **Availability Checker (`templates/bookings/facility_detail.html`)**: Uses `fetch('/api/booked-slots/<pk>/?date=...')` to dynamically display booked slots without reloading the page.
- **Dynamic Document Uploads (`templates/bookings/create_booking.html`)**: Allows adding multiple `BookingDocument` rows dynamically with JavaScript (`addDocField()`), processed in `create_booking` via `request.POST.getlist('doc_type')` and `request.FILES.getlist('document')`.

---

## 9. Essential Commands Cheat Sheet

Run these inside `c:\Users\aryan\Desktop\MY PROJECTS\EDUREV DJANGO`:

| Command | What it does |
|---------|--------------|
| `python manage.py runserver` | Starts the local development server at `http://127.0.0.1:8000/` |
| `python manage.py check` | Checks the project for configuration or syntax issues |
| `python manage.py makemigrations` | Creates migration files after editing `models.py` |
| `python manage.py migrate` | Applies migrations to `db.sqlite3` |
| `python manage.py seed_facilities` | Populates 17 sample CampusSource facilities (`--clear` resets first) |
| `python manage.py createsuperuser` | Creates a Django superuser for `/admin/` |
| `python manage.py shell` | Opens an interactive Python shell with Django ORM loaded |
| `python manage.py dbshell` | Opens the SQLite command-line client |

---

## 10. Common Viva / Interview Questions & Answers

**Q1: Why did you create a `CustomUser` model instead of using Django's default `User`?**  
Because campus students need extra fields (`role`, `registration_number`, `department`, `program`, `year_of_study`, `is_approved`, `profile_picture`) that Django's default `User` doesn't have. Extending `AbstractUser` and setting `AUTH_USER_MODEL = 'accounts.CustomUser'` lets us keep all built-in auth features while adding custom fields.

**Q2: How does your system prevent double-booking a facility?**  
In `BookingForm.clean()` (`bookings/forms.py`), we query `Booking.objects.filter(facility=facility, booking_date=booking_date, status__in=['pending', 'approved'])` and exclude bookings that end before our `start_time` (`end_time__lte=start_time`) or start after our `end_time` (`start_time__gte=end_time`). Any remaining record is an overlap, so we raise a `ValidationError`.

**Q3: Why are there only 3 paths in `campussource/urls.py`?**  
Django uses `include()` for modularity. The root `urls.py` delegates `/accounts/` to `accounts/urls.py` and `/` to `bookings/urls.py`, keeping each app self-contained and easy to maintain.

**Q4: How do you restrict admin-only pages from students?**  
Every protected view uses `@login_required` to ensure the user is logged in, and admin views explicitly check `if not request.user.is_admin_user:` and redirect non-admins to `student_dashboard`.

**Q5: What does `form.save(commit=False)` do in `create_booking`?**  
It creates the `Booking` Python object from form data without writing it to SQLite yet, allowing the view to attach `booking.student = request.user` and `booking.facility = facility` before calling `booking.save()`.

**Q6: How does the "Check Availability" button work without refreshing the page?**  
JavaScript on `facility_detail.html` calls `fetch('/api/booked-slots/<facility_pk>/?date=YYYY-MM-DD')`. The `get_booked_slots` view returns a `JsonResponse` with all `pending`/`approved` time slots for that date, and JS renders them into the DOM.
