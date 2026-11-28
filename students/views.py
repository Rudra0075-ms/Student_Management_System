from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import StudentForm
from .models import Student


def visible_students_for(user):
    """Staff can administer all records; regular users see only their own."""
    records = Student.objects.all()
    if not user.is_staff:
        records = records.filter(owner=user)
    return records


@login_required
def home(request):
    total_students = visible_students_for(request.user).count()
    return render(request, "students/home.html", {"total_students": total_students})


@login_required
def student_list(request):
    query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "id")
    students = visible_students_for(request.user)

    if query:
        students = students.filter(Q(name__icontains=query) | Q(email__icontains=query))

    ordering = {"name": "name", "age": "age"}.get(sort, "-id")
    students = students.order_by(ordering)

    page = Paginator(students, 10).get_page(request.GET.get("page"))
    return render(request, "students/student_list.html", {
        "students": page,
        "query": query,
        "sort": sort,
    })


@login_required
def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            student = form.save(commit=False)
            student.owner = request.user
            student.save()
            messages.success(request, "Student record created.")
            return redirect("student_list")
    else:
        form = StudentForm()

    return render(request, "students/add_student.html", {"form": form})


@login_required
def edit_student(request, id):
    student = get_object_or_404(visible_students_for(request.user), pk=id)

    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student record updated.")
            return redirect("student_list")
    else:
        form = StudentForm(instance=student)

    return render(request, "students/edit_student.html", {"form": form})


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
        return render(request, "students/login.html", {
            "error": "The username or password was not recognised."
        })

    return render(request, "students/login.html")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created. Sign in to continue.")
        return redirect("login")

    return render(request, "students/signup.html", {"form": form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")
