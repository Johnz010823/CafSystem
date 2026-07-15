from decimal import Decimal
from django.db import models
from django.urls import reverse

PASSING_MAX_GRADE = Decimal("3.0")  # 1.0 (highest) - 5.0 (fail); passing is <= 3.0

# Fixed grade choices — continuous scale in 0.1 increments from 1.0 to 5.0,
# plus the non-numeric status codes.
NUMERIC_GRADE_CHOICES = [
    (str(Decimal("1.0") + Decimal("0.1") * i), str(Decimal("1.0") + Decimal("0.1") * i))
    for i in range(41)  # 1.0, 1.1, 1.2, ... 5.0
]
GRADE_CHOICES = NUMERIC_GRADE_CHOICES + [
    ("INC", "INC — Incomplete"),
    ("DRP", "DRP — Dropped"),
    ("W", "W — Withdrawn"),
    ("NG", "NG — No Grade"),
]
NUMERIC_GRADE_VALUES = {code for code, _ in NUMERIC_GRADE_CHOICES}

GRADE_STATUS_PASSED = "PASSED"
GRADE_STATUS_FAILED = "FAILED"
GRADE_STATUS_INCOMPLETE = "INCOMPLETE"
GRADE_STATUS_DROPPED = "DROPPED"
GRADE_STATUS_WITHDRAWN = "WITHDRAWN"
GRADE_STATUS_ONGOING = "ONGOING"

GRADE_STATUS_LABELS = {
    GRADE_STATUS_PASSED: "Passed",
    GRADE_STATUS_FAILED: "Failed",
    GRADE_STATUS_INCOMPLETE: "Incomplete",
    GRADE_STATUS_DROPPED: "Dropped",
    GRADE_STATUS_WITHDRAWN: "Withdrawn",
    GRADE_STATUS_ONGOING: "Ongoing",
}

SEMESTER_CHOICES = [
    ("1", "1st Semester"),
    ("2", "2nd Semester"),
    ("SUM", "Summer"),
]

STATUS_CHOICES = [
    ("ACTIVE", "Active"),
    ("GRADUATED", "Graduated"),
    ("DROPPED", "Dropped"),
    ("LOA", "Leave of Absence"),
]

YEAR_LEVEL_CHOICES = [
    (1, "First Year"),
    (2, "Second Year"),
    (3, "Third Year"),
    (4, "Fourth Year"),
    (5, "Fifth Year"),
]


class Program(models.Model):
    """An academic program / course, e.g. BS Forestry, BSA - Agronomy."""

    code = models.CharField(max_length=20, unique=True, help_text="e.g. BSF, BSA-AGRO, BSA-ANSCI")
    name = models.CharField(max_length=255)
    department = models.CharField(max_length=255, blank=True)
    effective_school_year = models.CharField(max_length=20, blank=True, help_text="e.g. 2026-2027")
    max_year_level = models.PositiveSmallIntegerField(default=4)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class ProspectusItem(models.Model):
    """A single subject slot in a program's official prospectus."""

    program = models.ForeignKey(Program, related_name="prospectus_items", on_delete=models.CASCADE)
    year_level = models.PositiveSmallIntegerField(choices=YEAR_LEVEL_CHOICES)
    semester = models.CharField(max_length=3, choices=SEMESTER_CHOICES)
    order = models.PositiveSmallIntegerField(default=0)

    subject_code = models.CharField(max_length=40)
    subject_title = models.CharField(max_length=255)
    units = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    hours = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    prerequisite = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["program", "year_level", "semester", "order"]
        verbose_name = "Prospectus Item"
        verbose_name_plural = "Prospectus Items"

    def __str__(self):
        return f"{self.program.code} Y{self.year_level} {self.get_semester_display()} - {self.subject_code}"


class Student(models.Model):
    student_id = models.CharField(max_length=20, unique=True)
    last_name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    photo = models.ImageField(upload_to="student_photos/", blank=True, null=True)

    program = models.ForeignKey(Program, related_name="students", on_delete=models.PROTECT)
    curriculum_year = models.CharField(max_length=20, blank=True, help_text="Curriculum school year, e.g. 2026-2027")
    admission_year = models.CharField(max_length=20, blank=True)
    year_level = models.PositiveSmallIntegerField(choices=YEAR_LEVEL_CHOICES, default=1)
    section = models.CharField(max_length=20, blank=True)
    academic_year = models.CharField(max_length=20, blank=True, help_text="Current academic year, e.g. 2026-2027")

    adviser = models.CharField(max_length=150, blank=True)
    contact_number = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="ACTIVE")

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"

    @property
    def full_name(self):
        middle = f" {self.middle_name[0]}." if self.middle_name else ""
        return f"{self.first_name}{middle} {self.last_name}"

    def get_absolute_url(self):
        return reverse("academics:student_detail", args=[self.student_id])

    def items_for_year(self, year_level):
        return self.program.prospectus_items.filter(year_level=year_level)

    def grade_for(self, prospectus_item):
        return self.grades.filter(prospectus_item=prospectus_item).first()

    def year_level_status(self, year_level):
        """Return dict describing completion state of a given year level."""
        items = list(self.items_for_year(year_level))
        rows = []
        all_passed = True
        any_graded = False
        for item in items:
            grade = self.grade_for(item)
            passed = False
            if grade and grade.grade_value:
                any_graded = True
                passed = grade.is_passed
            if not passed:
                all_passed = False
            rows.append({"item": item, "grade": grade, "passed": passed})
        return {
            "rows": rows,
            "complete": bool(items) and all_passed,
            "any_graded": any_graded,
        }

    def evaluate_progression(self):
        """Advance year_level automatically if all current-year subjects are passed.

        Returns True if the student's year level was advanced.
        """
        status = self.year_level_status(self.year_level)
        if status["complete"] and self.year_level < self.program.max_year_level:
            self.year_level += 1
            self.save(update_fields=["year_level"])
            return True
        return False

    def full_prospectus(self):
        """Return prospectus organized by year level with completion info."""
        years = sorted(set(self.program.prospectus_items.values_list("year_level", flat=True)))
        result = []
        for yl in years:
            status = self.year_level_status(yl)
            result.append({
                "year_level": yl,
                "year_level_display": dict(YEAR_LEVEL_CHOICES).get(yl, yl),
                **status,
                "is_current": yl == self.year_level,
            })
        return result

    # ------------------------------------------------------------------
    # Automatic grade computation — semester GWA, cumulative GWA, units,
    # and overall academic status. All derived on the fly from Grade rows
    # so the numbers are always in sync with whatever was last saved.
    # ------------------------------------------------------------------
    def _graded_rows(self):
        """All grades with their prospectus item, select_related for efficiency."""
        return self.grades.select_related("prospectus_item").all()

    @staticmethod
    def _weighted_average(grades_qs):
        total_weighted = Decimal("0")
        total_units = Decimal("0")
        for g in grades_qs:
            numeric = g.numeric_value
            if numeric is not None:
                total_weighted += numeric * g.prospectus_item.units
                total_units += g.prospectus_item.units
        if total_units == 0:
            return None
        return (total_weighted / total_units).quantize(Decimal("0.01"))

    def semester_gwa(self, school_year, semester):
        qs = self._graded_rows().filter(
            school_year=school_year, prospectus_item__semester=semester
        )
        return self._weighted_average(qs)

    def cumulative_gwa(self):
        return self._weighted_average(self._graded_rows())

    def earned_units(self):
        total = Decimal("0")
        for g in self._graded_rows():
            if g.is_passed:
                total += g.prospectus_item.units
        return total

    def total_curriculum_units(self):
        total = Decimal("0")
        for item in self.program.prospectus_items.all():
            total += item.units
        return total

    def remaining_units(self):
        return self.total_curriculum_units() - self.earned_units()

    def subject_counts(self):
        counts = {"PASSED": 0, "FAILED": 0, "INCOMPLETE": 0, "DROPPED": 0, "WITHDRAWN": 0, "ONGOING": 0}
        for g in self._graded_rows():
            counts[g.status] += 1
        # Subjects in the curriculum that have no Grade row yet also count as ongoing.
        total_items = self.program.prospectus_items.count()
        graded_items = self._graded_rows().count()
        counts["ONGOING"] += max(total_items - graded_items, 0)
        return counts

    def academic_status(self):
        """Overall academic standing: Failed if any failed subject with no retake info,
        Incomplete if any INC pending, In Progress if currently enrolled with ongoing subjects,
        otherwise Passed/Good Standing."""
        counts = self.subject_counts()
        if counts["FAILED"] > 0:
            return "Failed Subject(s) — Needs Attention"
        if counts["INCOMPLETE"] > 0:
            return "Incomplete"
        if counts["ONGOING"] > 0:
            return "In Progress"
        return "Passed / Good Standing"

    def academic_summary(self):
        """One-stop dict for the dashboard panel and print view."""
        counts = self.subject_counts()
        return {
            "cumulative_gwa": self.cumulative_gwa(),
            "earned_units": self.earned_units(),
            "total_units": self.total_curriculum_units(),
            "remaining_units": self.remaining_units(),
            "passed": counts["PASSED"],
            "failed": counts["FAILED"],
            "incomplete": counts["INCOMPLETE"],
            "dropped": counts["DROPPED"],
            "withdrawn": counts["WITHDRAWN"],
            "ongoing": counts["ONGOING"],
            "year_level_display": self.get_year_level_display(),
            "academic_status": self.academic_status(),
        }


class Grade(models.Model):
    student = models.ForeignKey(Student, related_name="grades", on_delete=models.CASCADE)
    prospectus_item = models.ForeignKey(ProspectusItem, related_name="grades", on_delete=models.CASCADE)
    school_year = models.CharField(max_length=20, blank=True)
    grade_value = models.CharField(
        max_length=5, choices=GRADE_CHOICES, blank=True,
        help_text="Scale 1.0-5.0 in 0.1 increments, or INC/DRP/W/NG. Blank = ungraded.",
    )
    remarks = models.CharField(max_length=100, blank=True, help_text="Optional free-text note")
    date_encoded = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "prospectus_item")

    def __str__(self):
        return f"{self.student.student_id} - {self.prospectus_item.subject_code}: {self.grade_value or '—'}"

    @property
    def numeric_value(self):
        """Return the grade as a Decimal if it's a numeric grade, else None."""
        if self.grade_value in NUMERIC_GRADE_VALUES:
            return Decimal(self.grade_value)
        return None

    @property
    def status(self):
        """Compute the subject-level academic status from the raw grade code."""
        if not self.grade_value or self.grade_value == "NG":
            return GRADE_STATUS_ONGOING
        if self.grade_value == "INC":
            return GRADE_STATUS_INCOMPLETE
        if self.grade_value == "DRP":
            return GRADE_STATUS_DROPPED
        if self.grade_value == "W":
            return GRADE_STATUS_WITHDRAWN
        numeric = self.numeric_value
        if numeric is not None:
            return GRADE_STATUS_PASSED if numeric <= PASSING_MAX_GRADE else GRADE_STATUS_FAILED
        return GRADE_STATUS_ONGOING

    @property
    def status_display(self):
        return GRADE_STATUS_LABELS[self.status]

    @property
    def is_passed(self):
        return self.status == GRADE_STATUS_PASSED

    @property
    def weighted_grade(self):
        """grade x units — used for the weighted-average / GWA computation."""
        numeric = self.numeric_value
        if numeric is None:
            return None
        return numeric * self.prospectus_item.units

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Automatic prospectus progression trigger
        self.student.evaluate_progression()
