from django.shortcuts import redirect, render
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .forms import ContactForm, LoginForm, PasswordChangeForm, RegistrationForm
from .models import Contact


def get_logged_user(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    try:
        return User.objects.get(id=user_id)
    except User.DoesNotExist:
        return None


def index(request):
    if request.session.get('user_id'):
        return redirect('dashboard')
    return redirect('login')


def register_view(request):
    if request.session.get('user_id'):
        return redirect('dashboard')

    form = RegistrationForm(request.POST or None)
    error = None
    if request.method == 'POST':
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            if User.objects.filter(username=username).exists():
                error = 'Username already exists. Choose another username.'
            else:
                user = User.objects.create_user(username=username, email=email, password=password)
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                return redirect('dashboard')

    return render(request, 'registration.html', {'form': form, 'error': error})


def login_view(request):
    if request.session.get('user_id'):
        return redirect('dashboard')

    form = LoginForm(request.POST or None)
    error = None
    if request.method == 'POST':
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user is not None:
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                return redirect('dashboard')
            error = 'Invalid username or password.'

    return render(request, 'login.html', {'form': form, 'error': error})


def logout_view(request):
    request.session.flush()
    return redirect('login')


def dashboard_view(request):
    user = get_logged_user(request)
    if not user:
        return redirect('login')
    return render(request, 'dashboard.html', {'username': user.username})


def contact_add_view(request):
    user = get_logged_user(request)
    if not user:
        return redirect('login')

    form = ContactForm(request.POST or None)
    success = None
    if request.method == 'POST':
        if form.is_valid():
            Contact.objects.create(
                user=user,
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
            )
            success = 'Contact saved successfully.'
            form = ContactForm()

    return render(request, 'contact_form.html', {'form': form, 'success': success, 'username': user.username})


def contact_list_view(request):
    user = get_logged_user(request)
    if not user:
        return redirect('login')

    contacts = Contact.objects.filter(user=user).order_by('-created_at')
    return render(request, 'contact_list.html', {'contacts': contacts, 'username': user.username})


def change_password_view(request):
    user = get_logged_user(request)
    if not user:
        return redirect('login')

    form = PasswordChangeForm(request.POST or None)
    message = None
    error = None
    if request.method == 'POST':
        if form.is_valid():
            old_password = form.cleaned_data['old_password']
            new_password = form.cleaned_data['new_password']
            if not user.check_password(old_password):
                error = 'Old password is incorrect.'
            else:
                user.set_password(new_password)
                user.save()
                message = 'Password changed successfully. Please log in again.'
                request.session.flush()
                return redirect('login')
        else:
            error = 'Please fix the errors in the form.'

    return render(request, 'change_password.html', {'form': form, 'error': error, 'message': message, 'username': user.username})
