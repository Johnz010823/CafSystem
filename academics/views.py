from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import StudentSearchForm
from .models import Program, Student, ProspectusItem, Grade, GRADE_CHOICES


def home(request):
    context = {
        "program_count": Program.objects.count(),
        "student_count": Student.objects.count(),
        "programs": Program.objects.all(),
    }
    return render(request, "academics/home.html", context)


@login_required
def student_search(request):
    form = StudentSearchForm(request.GET or None)
    students = Student.objects.select_related("program").all()

    if form.is_valid():
        q = form.cleaned_data.get("q")
        if q:
            students = students.filter(
                Q(student_id__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(middle_name__icontains=q)
            )
        if form.cleaned_data.get("program"):
            students = students.filter(program=form.cleaned_data["program"])
        if form.cleaned_data.get("section"):
            students = students.filter(section__icontains=form.cleaned_data["section"])
        if form.cleaned_data.get("year_level"):
            students = students.filter(year_level=form.cleaned_data["year_level"])
        if form.cleaned_data.get("academic_year"):
            students = students.filter(academic_year__icontains=form.cleaned_data["academic_year"])
        if form.cleaned_data.get("status"):
            students = students.filter(status=form.cleaned_data["status"])

    paginator = Paginator(students, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "academics/student_search.html", {"form": form, "page_obj": page_obj})


@login_required
def student_detail(request, student_id):
    student = get_object_or_404(Student.objects.select_related("program"), student_id=student_id)
    prospectus = student.full_prospectus()
    summary = student.academic_summary()
    return render(request, "academics/student_detail.html", {
        "student": student, "prospectus": prospectus, "summary": summary,
        "grade_choices": GRADE_CHOICES,
    })


@login_required
def student_prospectus_print(request, student_id):
    student = get_object_or_404(Student.objects.select_related("program"), student_id=student_id)
    prospectus = student.full_prospectus()
    summary = student.academic_summary()
    return render(request, "academics/prospectus_print.html", {
        "student": student, "prospectus": prospectus, "summary": summary,
    })


@login_required
@require_POST
def update_grade(request, student_id):
    """AJAX endpoint: staff-only inline grade entry from the prospectus table.

    Students must not be able to edit grades — enforced here server-side
    (not just hidden in the UI).
    """
    if not request.user.is_staff:
        return HttpResponseForbidden("Only staff can update grades.")

    student = get_object_or_404(Student, student_id=student_id)
    prospectus_item_id = request.POST.get("prospectus_item_id")
    grade_value = request.POST.get("grade_value", "").strip()
    school_year = request.POST.get("school_year", "").strip() or student.academic_year

    prospectus_item = get_object_or_404(ProspectusItem, pk=prospectus_item_id, program=student.program)

    valid_values = {code for code, _ in GRADE_CHOICES}
    if grade_value and grade_value not in valid_values:
        return JsonResponse({"ok": False, "error": "Invalid grade value."}, status=400)

    grade, _created = Grade.objects.update_or_create(
        student=student,
        prospectus_item=prospectus_item,
        defaults={"grade_value": grade_value, "school_year": school_year},
    )

    weighted = grade.weighted_grade
    return JsonResponse({
        "ok": True,
        "grade_value": grade.grade_value,
        "status": grade.status,
        "status_label": grade.status_display,
        "weighted_grade": str(weighted) if weighted is not None else None,
        "year_level": student.year_level,
        "summary": {
            k: (str(v) if v is not None else None) for k, v in student.academic_summary().items()
        },
    })
