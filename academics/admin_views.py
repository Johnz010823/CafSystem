"""
Custom admin panel — a separate, site-styled management dashboard
distinct from Django's built-in /admin/. Everything here is restricted
to staff users via @staff_member_required.
"""
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from .forms import ProgramForm, ProspectusItemForm, StudentForm, GradeForm
from .models import Program, ProspectusItem, Student, Grade


def staff_required(view_func):
    """Alias combining login + staff check with a friendly redirect."""
    return staff_member_required(view_func, login_url="login")


# ---------------------------------------------------------------- dashboard
@staff_required
def dashboard(request):
    context = {
        "program_count": Program.objects.count(),
        "student_count": Student.objects.count(),
        "prospectus_count": ProspectusItem.objects.count(),
        "grade_count": Grade.objects.count(),
        "active_count": Student.objects.filter(status="ACTIVE").count(),
        "recent_students": Student.objects.select_related("program").order_by("-id")[:5],
    }
    context["active"] = "dashboard"
    return render(request, "academics/manage/dashboard.html", context)


# ---------------------------------------------------------------- programs
@staff_required
def program_list(request):
    q = request.GET.get("q", "").strip()
    programs = Program.objects.all()
    if q:
        programs = programs.filter(Q(code__icontains=q) | Q(name__icontains=q))
    return render(request, "academics/manage/program_list.html", {"programs": programs, "q": q, "active": "programs"})


@staff_required
def program_form(request, pk=None):
    instance = get_object_or_404(Program, pk=pk) if pk else None
    if request.method == "POST":
        form = ProgramForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, f"Program {'updated' if instance else 'created'} successfully.")
            return redirect("academics:manage_program_list")
    else:
        form = ProgramForm(instance=instance)
    return render(request, "academics/manage/program_form.html", {"form": form, "instance": instance, "active": "programs"})


@staff_required
def program_delete(request, pk):
    program = get_object_or_404(Program, pk=pk)
    if request.method == "POST":
        program.delete()
        messages.success(request, "Program deleted.")
        return redirect("academics:manage_program_list")
    return render(request, "academics/manage/confirm_delete.html", {
        "object": program, "cancel_url": "academics:manage_program_list", "active": "programs",
    })


# ---------------------------------------------------------------- prospectus items
@staff_required
def prospectus_list(request):
    items = ProspectusItem.objects.select_related("program").all()
    program_id = request.GET.get("program", "")
    if program_id:
        items = items.filter(program_id=program_id)
    return render(request, "academics/manage/prospectus_list.html", {
        "items": items, "programs": Program.objects.all(), "selected_program": program_id, "active": "prospectus",
    })


@staff_required
def prospectus_form(request, pk=None):
    instance = get_object_or_404(ProspectusItem, pk=pk) if pk else None
    if request.method == "POST":
        form = ProspectusItemForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, f"Prospectus item {'updated' if instance else 'created'} successfully.")
            return redirect("academics:manage_prospectus_list")
    else:
        form = ProspectusItemForm(instance=instance)
    return render(request, "academics/manage/prospectus_form.html", {"form": form, "instance": instance, "active": "prospectus"})


@staff_required
def prospectus_delete(request, pk):
    item = get_object_or_404(ProspectusItem, pk=pk)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Prospectus item deleted.")
        return redirect("academics:manage_prospectus_list")
    return render(request, "academics/manage/confirm_delete.html", {
        "object": item, "cancel_url": "academics:manage_prospectus_list", "active": "prospectus",
    })


# ---------------------------------------------------------------- students
@staff_required
def manage_student_list(request):
    q = request.GET.get("q", "").strip()
    students = Student.objects.select_related("program").all()
    if q:
        students = students.filter(
            Q(student_id__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    paginator = Paginator(students, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "academics/manage/student_list.html", {"page_obj": page_obj, "q": q, "active": "students"})


@staff_required
def manage_student_form(request, student_id=None):
    instance = get_object_or_404(Student, student_id=student_id) if student_id else None
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, f"Student {'updated' if instance else 'created'} successfully.")
            return redirect("academics:manage_student_list")
    else:
        form = StudentForm(instance=instance)
    return render(request, "academics/manage/student_form.html", {"form": form, "instance": instance, "active": "students"})


@staff_required
def manage_student_delete(request, student_id):
    student = get_object_or_404(Student, student_id=student_id)
    if request.method == "POST":
        student.delete()
        messages.success(request, "Student deleted.")
        return redirect("academics:manage_student_list")
    return render(request, "academics/manage/confirm_delete.html", {
        "object": student, "cancel_url": "academics:manage_student_list", "active": "students",
    })


# ---------------------------------------------------------------- grades
@staff_required
def grade_form(request, pk=None):
    instance = get_object_or_404(Grade, pk=pk) if pk else None
    student_id = request.GET.get("student")
    initial = {}
    if student_id and not instance:
        initial["student"] = get_object_or_404(Student, student_id=student_id).pk

    if request.method == "POST":
        form = GradeForm(request.POST, instance=instance)
        if form.is_valid():
            grade = form.save()
            messages.success(request, f"Grade {'updated' if instance else 'recorded'} successfully.")
            return redirect("academics:manage_student_edit", student_id=grade.student.student_id)
    else:
        form = GradeForm(instance=instance, initial=initial)
    return render(request, "academics/manage/grade_form.html", {"form": form, "instance": instance, "active": "students"})


@staff_required
def grade_delete(request, pk):
    grade = get_object_or_404(Grade, pk=pk)
    student_id = grade.student.student_id
    if request.method == "POST":
        grade.delete()
        messages.success(request, "Grade deleted.")
        return redirect("academics:manage_student_edit", student_id=student_id)
    return render(request, "academics/manage/confirm_delete.html", {
        "object": grade, "cancel_url": "academics:manage_student_list", "active": "students",
    })
