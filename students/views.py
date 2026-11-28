from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db import connection
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import StudentForm
from .models import Student


@require_GET
def health_check(request):
    """Readiness endpoint: only report healthy when the database responds."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse({"status": "unhealthy", "database": "unavailable"}, status=503)
    return JsonResponse({"status": "ok", "database": "ok"})


def visible_students_for(user):
    """Staff can administer all records; regular accounts only see their own."""
    if user.is_staff:
        return Student.objects.all()
    return Student.objects.filter(created_by=user)


@login_required
def home(request):
    total_students = visible_students_for(request.user).count()
    return render(request, "students/home.html", {"total_students": total_students})


@login_required
def student_list(request):
    query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "id")
    sort_field = {"id": "id", "name": "name", "age": "age"}.get(sort, "id")

    students = visible_students_for(request.user)
    if query:
        students = students.filter(Q(name__icontains=query) | Q(email__icontains=query))

    page_obj = Paginator(students.order_by(sort_field), 9).get_page(request.GET.get("page"))
    return render(request, "students/student_list.html", {"students": page_obj, "query": query, "sort": sort_field})


@login_required
def add_student(request):
    form = StudentForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        student = form.save(commit=False)
        student.created_by = request.user
        student.save()
        messages.success(request, "Student record added.")
        return redirect("student_list")
    return render(request, "students/add_student.html", {"form": form})


@login_required
def edit_student(request, id):
    student = get_object_or_404(visible_students_for(request.user), pk=id)
    form = StudentForm(request.POST or None, request.FILES or None, instance=student)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Student record updated.")
        return redirect("student_list")
    return render(request, "students/edit_student.html", {"form": form, "student": student})


@login_required
@require_POST
def delete_student(request, id):
    student = get_object_or_404(visible_students_for(request.user), pk=id)
    student.delete()
    messages.success(request, "Student record deleted.")
    return redirect("student_list")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username", "").strip(),
            password=request.POST.get("password", ""),
        )
        if user is not None:
            login(request, user)
            return redirect("home")
        return render(request, "students/login.html", {"error": "Invalid username or password."})
    return render(request, "students/login.html")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created. You can now sign in.")
        return redirect("login")
    return render(request, "students/signup.html", {"form": form})


@require_POST
@login_required
def logout_view(request):
    logout(request)
    return redirect("login")
