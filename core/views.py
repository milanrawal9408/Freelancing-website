from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages

from .models import User, Role, Job, JobApplication
from utils.validators.email_validator import validate as email_validate
from utils.validators.password_validator import validate as password_validate

def get_logged_in_user(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    return User.objects.filter(id=user_id).first()

def client_home(request: HttpRequest):
    user = get_logged_in_user(request)
    if user is None or user.role.name != "Client":
        return redirect('/core/login')

    jobs = Job.objects.filter(client=user).order_by('-created_at')

    return render(request, 'client_home.html', {
        "jobs": jobs
    })

def freelancer_home(request: HttpRequest):
    user = get_logged_in_user(request)
    if user is None or user.role.name != "Freelancer":
        return redirect('/core/login')

    jobs = Job.objects.all().order_by('-created_at')

    return render(request, 'freelancer_home.html', {
        "jobs": jobs
    })

def home(request: HttpRequest):
    return render(request, 'home.html')

def show_login(request: HttpRequest):
    if request.method == "GET":
        user = get_logged_in_user(request)
        if user:
            if user.role.name == "Client":
                return redirect('/core/client-home')
            if user.role.name == "Freelancer":
                return redirect('/core/freelancer-home')
        return render(request, 'login.html')
    return login(request)

def login(request: HttpRequest):
    email = request.POST.get('email')
    password = request.POST.get('password')

    if not email or not password:
        return render(request, 'login.html', {
            "error": "Email and Password are required"
        })

    user = User.objects.filter(email=email).first()

    if user is None or not check_password(password, user.password_hash):
        return render(request, 'login.html', {
            "error": "Invalid email or password"
        })

    request.session['user_id'] = user.id

    if user.role.name == "Client":
        return redirect('/core/client-home')
    elif user.role.name == "Freelancer":
        return redirect('/core/freelancer-home')

    return render(request, 'login.html', {
        "error": "Invalid user role"
    })

def show_signup(request: HttpRequest):
    request.session.flush()
    if request.method == "GET":
        return render(request, 'signup.html')
    return signup(request)

def signup(request: HttpRequest):
    email = request.POST.get('email')
    password = request.POST.get('password')
    confirm_password = request.POST.get('confirm_password')
    role_name = request.POST.get('role')

    if not all([email, password, confirm_password, role_name]):
        return render(request, 'signup.html', {
            "error": "All fields are required"
        })

    if password != confirm_password:
        return render(request, 'signup.html', {
            "error": "Passwords do not match"
        })

    if not email_validate(email):
        return render(request, 'signup.html', {
            "error": "Invalid email format"
        })

    if not password_validate(password):
        return render(request, 'signup.html', {
            "error": "Password must contain 8+ characters, a capital, small letter, number, and special character."
        })

    if User.objects.filter(email=email).exists():
        return render(request, 'signup.html', {
            "error": "Email already exists"
        })

    role = Role.objects.filter(name=role_name).first()
    if role is None:
        return render(request, 'signup.html', {
            "error": "Invalid role selected"
        })

    User.objects.create(
        email=email,
        password_hash=make_password(password),
        role=role
    )

    messages.success(request, "Registered Successfully! Please login.")
    return redirect('/core/login')

def logout(request: HttpRequest):
    request.session.flush()
    return redirect('/core/login')

def post_job(request: HttpRequest):
    user = get_logged_in_user(request)

    if user is None or user.role.name != "Client":
        return redirect('/core/login')

    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        budget = request.POST.get('budget')

        if not title or not description or not budget:
            return render(request, 'post_job.html', {
                "error": "All fields are required"
            })

        Job.objects.create(
            client=user,
            title=title,
            description=description,
            budget=budget
        )

        return redirect('/core/client-home')

    return render(request, 'post_job.html')

def browse_jobs(request: HttpRequest):
    user = get_logged_in_user(request)
    if user is None or user.role.name != "Freelancer":
        return redirect('/core/login')

    jobs = Job.objects.all().order_by('-created_at')

    applied_jobs = JobApplication.objects.filter(
        freelancer=user
    ).values_list('job_id', flat=True)

    return render(request, 'browse_jobs.html', {
        "jobs": jobs,
        "applied_jobs": applied_jobs
    })

def apply_job(request: HttpRequest, job_id):
    user = get_logged_in_user(request)

    if user is None or user.role.name != "Freelancer":
        return redirect('/core/login')

    job = Job.objects.filter(id=job_id).first()
    if job is None:
        return redirect('/core/browse-jobs')

    # prevent duplicate application
    already_applied = JobApplication.objects.filter(
        job=job,
        freelancer=user
    ).exists()

    if JobApplication.objects.filter(job=job, freelancer=user).exists():
        return redirect('/core/browse-jobs/')

    if not already_applied:
        JobApplication.objects.create(
            job=job,
            freelancer=user
        )

    return redirect('/core/browse-jobs')