from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.models import Group
from django.contrib import messages
from .forms import StudentRegisterForm, LoginForm


def register_view(request):
    """Register a new student account (POST-Redirect-GET)."""
    if request.user.is_authenticated:
        return redirect('resource_list')

    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, 'Account created successfully! Please log in.')
            return redirect('login')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = StudentRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Log in a student or admin user and set session + cookie."""
    if request.user.is_authenticated:
        return redirect('resource_list')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            # Store role in session and username in a cookie (Unit VI)
            request.session['user_role'] = 'Admin' if user.is_staff else 'Student'
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')

            next_url = request.GET.get('next') or ('manage_resources' if user.is_staff else 'resource_list')
            response = redirect(next_url)
            response.set_cookie('campussource_user', user.username, max_age=60 * 60 * 24 * 7)
            return response
        messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    last_user = request.COOKIES.get('campussource_user', '')
    return render(request, 'accounts/login.html', {'form': form, 'last_user': last_user})


def logout_view(request):
    """Log out the current user and clear session."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    response = redirect('home')
    response.delete_cookie('campussource_user')
    # response.set_cookie('campussource_user','')
    return response
