"""
Email notification utilities for the LPU Campus Booking Platform.
All email functions are silent-fail — a broken SMTP config never crashes a user request.
"""

from django.core.mail import send_mail
from django.conf import settings


PLATFORM_NAME = "LPU Campus Booking Portal"
FROM_EMAIL = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@lpu-booking.ac.in')


# ─── Booking Notifications ────────────────────────────────────────────────────

def send_booking_submitted(booking):
    """Notify student that their booking request was received."""
    try:
        subject = f"[{PLATFORM_NAME}] Booking Request Received — {booking.facility.name}"
        message = f"""Hi {booking.student.first_name},

Your booking request has been submitted successfully and is awaiting admin approval.

📋 Booking Details:
  Facility   : {booking.facility.name} ({booking.facility.block})
  Date       : {booking.booking_date.strftime('%A, %d %B %Y')}
  Time       : {booking.start_time.strftime('%H:%M')} – {booking.end_time.strftime('%H:%M')}
  Purpose    : {booking.get_purpose_display()}
  Event      : {booking.event_name or '—'}
  Status     : Pending Approval

You will receive another email once the admin reviews your request.

Regards,
{PLATFORM_NAME}
"""
        send_mail(
            subject=subject,
            message=message,
            from_email=FROM_EMAIL,
            recipient_list=[booking.student.email],
            fail_silently=True,
        )
    except Exception:
        pass  # Never let email errors break the booking flow


def send_booking_approved(booking):
    """Notify student that their booking was approved."""
    try:
        subject = f"[{PLATFORM_NAME}] ✅ Booking Approved — {booking.facility.name}"
        message = f"""Hi {booking.student.first_name},

Great news! Your booking request has been APPROVED.

📋 Approved Booking:
  Facility   : {booking.facility.name} ({booking.facility.block})
  Date       : {booking.booking_date.strftime('%A, %d %B %Y')}
  Time       : {booking.start_time.strftime('%H:%M')} – {booking.end_time.strftime('%H:%M')}
  Purpose    : {booking.get_purpose_display()}
  Event      : {booking.event_name or '—'}
  Status     : ✅ Approved
{f"  Remarks    : {booking.admin_remarks}" if booking.admin_remarks else ""}

Please ensure you follow all campus facility usage guidelines.

Regards,
{PLATFORM_NAME}
"""
        send_mail(
            subject=subject,
            message=message,
            from_email=FROM_EMAIL,
            recipient_list=[booking.student.email],
            fail_silently=True,
        )
    except Exception:
        pass


def send_booking_rejected(booking):
    """Notify student that their booking was rejected."""
    try:
        subject = f"[{PLATFORM_NAME}] ❌ Booking Request Rejected — {booking.facility.name}"
        message = f"""Hi {booking.student.first_name},

We regret to inform you that your booking request has been REJECTED.

📋 Booking Details:
  Facility   : {booking.facility.name} ({booking.facility.block})
  Date       : {booking.booking_date.strftime('%A, %d %B %Y')}
  Time       : {booking.start_time.strftime('%H:%M')} – {booking.end_time.strftime('%H:%M')}
  Purpose    : {booking.get_purpose_display()}
  Status     : ❌ Rejected
{f"  Reason     : {booking.admin_remarks}" if booking.admin_remarks else ""}

You may submit a new booking request with updated details.
If you have questions, please contact the DSW office.

Regards,
{PLATFORM_NAME}
"""
        send_mail(
            subject=subject,
            message=message,
            from_email=FROM_EMAIL,
            recipient_list=[booking.student.email],
            fail_silently=True,
        )
    except Exception:
        pass


def send_booking_cancelled(booking):
    """Notify student (confirmation) that their booking was cancelled."""
    try:
        subject = f"[{PLATFORM_NAME}] Booking Cancelled — {booking.facility.name}"
        message = f"""Hi {booking.student.first_name},

Your booking has been cancelled as requested.

📋 Cancelled Booking:
  Facility   : {booking.facility.name} ({booking.facility.block})
  Date       : {booking.booking_date.strftime('%A, %d %B %Y')}
  Time       : {booking.start_time.strftime('%H:%M')} – {booking.end_time.strftime('%H:%M')}

You can submit a new booking anytime from the portal.

Regards,
{PLATFORM_NAME}
"""
        send_mail(
            subject=subject,
            message=message,
            from_email=FROM_EMAIL,
            recipient_list=[booking.student.email],
            fail_silently=True,
        )
    except Exception:
        pass


# ─── Account Notifications ────────────────────────────────────────────────────

def send_account_approved(student):
    """Notify student that their account was approved by admin."""
    try:
        subject = f"[{PLATFORM_NAME}] 🎉 Account Approved — Welcome!"
        message = f"""Hi {student.first_name},

Your student account has been APPROVED by the admin!

You can now log in and start booking campus facilities:
  👉 http://127.0.0.1:8000/accounts/login/

Your Details:
  Name               : {student.get_full_name()}
  Registration No.   : {student.registration_number or '—'}
  Department         : {student.department or '—'}
  Program            : {student.program or '—'}

Regards,
{PLATFORM_NAME}
"""
        send_mail(
            subject=subject,
            message=message,
            from_email=FROM_EMAIL,
            recipient_list=[student.email],
            fail_silently=True,
        )
    except Exception:
        pass


def send_registration_received(student):
    """Notify student that their registration is pending approval."""
    try:
        subject = f"[{PLATFORM_NAME}] Registration Received — Pending Approval"
        message = f"""Hi {student.first_name},

Thank you for registering on the LPU Campus Booking Portal!

Your account is currently pending admin approval.
You will receive another email once your account is approved.

Your Details:
  Name               : {student.get_full_name()}
  Username           : {student.username}
  Registration No.   : {student.registration_number or '—'}

Regards,
{PLATFORM_NAME}
"""
        send_mail(
            subject=subject,
            message=message,
            from_email=FROM_EMAIL,
            recipient_list=[student.email],
            fail_silently=True,
        )
    except Exception:
        pass


def send_new_booking_to_admin(booking, admin_emails):
    """Alert admins about a new pending booking."""
    if not admin_emails:
        return
    try:
        subject = f"[{PLATFORM_NAME}] New Booking Request — {booking.facility.name}"
        message = f"""A new booking request requires your review.

📋 Booking Details:
  Student    : {booking.student.get_full_name()} ({booking.student.registration_number or booking.student.username})
  Facility   : {booking.facility.name} ({booking.facility.block})
  Date       : {booking.booking_date.strftime('%A, %d %B %Y')}
  Time       : {booking.start_time.strftime('%H:%M')} – {booking.end_time.strftime('%H:%M')}
  Purpose    : {booking.get_purpose_display()}
  Event      : {booking.event_name or '—'}

Review at: http://127.0.0.1:8000/admin-bookings/{booking.pk}/review/

{PLATFORM_NAME} — Admin Panel
"""
        send_mail(
            subject=subject,
            message=message,
            from_email=FROM_EMAIL,
            recipient_list=admin_emails,
            fail_silently=True,
        )
    except Exception:
        pass

