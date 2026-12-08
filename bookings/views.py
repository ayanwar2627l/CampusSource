from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from resources.models import Resource
from resources.views import is_admin
from .models import Booking
from .forms import BookingForm


@login_required
def book_resource(request, resource_id):
    """Book an available resource for a specific date and time."""
    resource = get_object_or_404(Resource, pk=resource_id, is_available=True)

    if request.method == 'POST':
        form = BookingForm(request.POST, resource=resource)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.student = request.user
            booking.resource = resource
            booking.save()
            messages.success(request, 'Booking request submitted! Status: Pending.')
            return redirect('my_bookings')
    else:
        form = BookingForm(resource=resource)

    return render(request, 'bookings/book_resource.html', {
        'resource': resource,
        'form': form,
    })


@login_required
def my_bookings(request):
    """Display the logged-in student's bookings."""
    bookings = Booking.objects.filter(student=request.user).select_related('resource')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})

@login_required
def cancel_booking(request, pk):
    """Allow a student to cancel their own pending or approved booking."""
    booking = get_object_or_404(Booking, pk=pk, student=request.user)
    if request.method == 'POST' and booking.status in ['pending', 'approved']:
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Booking cancelled successfully.')
    return redirect('my_bookings')


@user_passes_test(is_admin, login_url='login')
def all_bookings(request):
    """Admin view to inspect all student bookings and filter by status."""
    status_filter = request.GET.get('status', '').strip()
    bookings = Booking.objects.select_related('student', 'resource')
    if status_filter:
        bookings = bookings.filter(status=status_filter)

    return render(request, 'bookings/all_bookings.html', {
        'bookings': bookings,
        'status_filter': status_filter,
        'status_choices': Booking.STATUS_CHOICES,
    })


@user_passes_test(is_admin, login_url='login')
def update_booking_status(request, pk, status):
    """Admin view to approve, disapprove, or reset a booking's status."""
    new_status = request.POST.get('status', status)
    if request.method == 'POST' and new_status in ['pending', 'approved', 'rejected']:
        booking = get_object_or_404(Booking, pk=pk)
        booking.status = new_status
        # booking.review.save()
        booking.save()
        labels = {'approved': 'Approved', 'rejected': 'Disapproved', 'pending': 'Pending'}
        messages.success(request, f'Booking #{booking.pk} ({booking.resource.name}) updated to {labels[new_status]}.')
    next_url = request.POST.get('next') or 'all_bookings'
    return redirect(next_url)
