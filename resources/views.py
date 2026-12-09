from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from .models import Resource
from .forms import ResourceForm


def is_admin(user):
    return user.is_authenticated and user.is_staff


def home_view(request):
    """Public landing page with session visit counter."""
    visits = request.session.get('visits', 0) + 1
    request.session['visits'] = visits

    available_resources = Resource.objects.filter(is_available=True)
    context = {
        'featured_resources': available_resources[:6],
        'total_resources': available_resources.count(),
        'visits': visits,
    }
    return render(request, 'resources/home.html', context)


@login_required
def resource_list(request):
    """User dashboard: view/search campus resources and see own booking status updates."""
    from bookings.models import Booking
    resources = Resource.objects.all()
    query = request.GET.get('q', '').strip()
    selected_type = request.GET.get('type', '').strip()

    if query:
        resources = resources.filter(
            Q(name__icontains=query) |
            Q(location__icontains=query) |
            Q(description__icontains=query)
        )
    if selected_type:
        resources = resources.filter(resource_type=selected_type)

    my_bookings = Booking.objects.filter(student=request.user).select_related('resource')
    context = {
        'resources': resources,
        'resource_types': Resource.RESOURCE_TYPES,
        'query': query,
        'selected_type': selected_type,
        'recent_bookings': my_bookings[:5],
        'pending_count': my_bookings.filter(status='pending').count(),
        'approved_count': my_bookings.filter(status='approved').count(),
        'rejected_count': my_bookings.filter(status='rejected').count(),
    }
    return render(request, 'resources/resource_list.html', context)


@login_required
def resource_detail(request, pk):
    """Display details of a single campus resource."""
    resource = get_object_or_404(Resource, pk=pk)
    return render(request, 'resources/resource_detail.html', {'resource': resource})


@login_required
def ask_assistant(request):
    """RAG-powered campus assistant view."""
    from .rag import run_rag_pipeline
    query = request.GET.get('q', '').strip()
    result = run_rag_pipeline(query) if query else None
    return render(request, 'resources/ask_assistant.html', {
        'query': query,
        'result': result,
    })


@user_passes_test(is_admin, login_url='login')
def manage_resources(request):
    """Admin dashboard to manage resources and review student bookings."""
    from bookings.models import Booking
    resources = Resource.objects.all()
    bookings = Booking.objects.select_related('student', 'resource').all()
    return render(request, 'resources/manage_resources.html', {
        'resources': resources,
        'bookings': bookings,
    })


@user_passes_test(is_admin, login_url='login')
def add_resource(request):
    """Admin view to add a new resource."""
    if request.method == 'POST':
        form = ResourceForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Resource added successfully.')
            return redirect('manage_resources')
    else:
        form = ResourceForm()

    return render(request, 'resources/resource_form.html', {'form': form, 'action': 'Add'})


@user_passes_test(is_admin, login_url='login')
def edit_resource(request, pk):
    """Admin view to update an existing resource."""
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == 'POST':
        form = ResourceForm(request.POST, instance=resource)
        if form.is_valid():
            form.save()
            messages.success(request, 'Resource updated successfully.')
            return redirect('manage_resources')
    else:
        form = ResourceForm(instance=resource)

    return render(request, 'resources/resource_form.html', {
        'form': form,
        'action': 'Update',
        'resource': resource,
    })


@user_passes_test(is_admin, login_url='login')
def delete_resource(request, pk):
    """Admin view to delete a resource."""
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == 'POST':
        resource.delete()
        messages.success(request, 'Resource deleted successfully.')
        return redirect('manage_resources')

    return render(request, 'resources/confirm_delete.html', {'resource': resource})


@user_passes_test(is_admin, login_url='login')
def toggle_availability(request, pk):
    """Admin view to toggle a resource's availability."""
    if request.method == 'POST':
        resource = get_object_or_404(Resource, pk=pk)
        resource.is_available = not resource.is_available
        resource.save()
        state = 'available' if resource.is_available else 'unavailable'
        messages.success(request, f'{resource.name} marked as {state}.')
    return redirect('manage_resources')
