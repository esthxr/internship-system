# Create your views here.

from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .forms import CustomUserCreationForm, InternshipRequestForm


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def dashboard(request):
    user = request.user

    if user.is_superuser:
        role = "Admin"
    elif user.groups.filter(name="Lecturer").exists():
        role = "Lecturer"
    elif user.groups.filter(name="Student").exists():
        role = "Student"
    else:
        role = "No Role"

    return render(request, 'accounts/dashboard.html', {
        'user': user,
        'role': role,
    })

@login_required
def lecturer_dashboard(request):
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied
    return render(request, 'accounts/lecturer_dashboard.html')

@login_required
def profile(request):
    user = request.user

    if user.is_superuser:
        role = "Admin"
    elif user.groups.filter(name="Lecturer").exists():
        role = "Lecturer"
    elif user.groups.filter(name="Student").exists():
        role = "Student"
    else:
        role = "No Role"

    return render(request, 'accounts/profile.html', {
        'user': user,
        'role': role,
    })

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})

@login_required
def create_internship_request(request):
    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)

        if form.is_valid():
            internship_request = form.save(commit=False)
            internship_request.student = request.user
            internship_request.save()

            return redirect('dashboard')
    else:
        form = InternshipRequestForm()

    return render(
        request,
        'accounts/internship_request.html',
        {'form': form}
    )