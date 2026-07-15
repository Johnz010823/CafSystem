from django import forms
from .models import Program, ProspectusItem, Student, Grade, STATUS_CHOICES, YEAR_LEVEL_CHOICES


TEXT_WIDGET = forms.TextInput(attrs={"class": "input"})


class ProgramForm(forms.ModelForm):
    class Meta:
        model = Program
        fields = ["code", "name", "department", "effective_school_year", "max_year_level"]
        widgets = {
            "code": TEXT_WIDGET,
            "name": TEXT_WIDGET,
            "department": TEXT_WIDGET,
            "effective_school_year": TEXT_WIDGET,
            "max_year_level": forms.NumberInput(attrs={"class": "input"}),
        }


class ProspectusItemForm(forms.ModelForm):
    class Meta:
        model = ProspectusItem
        fields = ["program", "year_level", "semester", "order", "subject_code",
                  "subject_title", "units", "hours", "prerequisite"]
        widgets = {
            "program": forms.Select(attrs={"class": "input"}),
            "year_level": forms.Select(attrs={"class": "input"}),
            "semester": forms.Select(attrs={"class": "input"}),
            "order": forms.NumberInput(attrs={"class": "input"}),
            "subject_code": TEXT_WIDGET,
            "subject_title": TEXT_WIDGET,
            "units": forms.NumberInput(attrs={"class": "input"}),
            "hours": forms.NumberInput(attrs={"class": "input"}),
            "prerequisite": TEXT_WIDGET,
        }


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["student_id", "last_name", "first_name", "middle_name", "photo",
                  "program", "curriculum_year", "admission_year", "year_level", "section",
                  "academic_year", "adviser", "contact_number", "email", "status"]
        widgets = {
            "student_id": TEXT_WIDGET,
            "last_name": TEXT_WIDGET,
            "first_name": TEXT_WIDGET,
            "middle_name": TEXT_WIDGET,
            "program": forms.Select(attrs={"class": "input"}),
            "curriculum_year": TEXT_WIDGET,
            "admission_year": TEXT_WIDGET,
            "year_level": forms.Select(attrs={"class": "input"}),
            "section": TEXT_WIDGET,
            "academic_year": TEXT_WIDGET,
            "adviser": TEXT_WIDGET,
            "contact_number": TEXT_WIDGET,
            "email": forms.EmailInput(attrs={"class": "input"}),
            "status": forms.Select(attrs={"class": "input"}),
        }


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ["student", "prospectus_item", "school_year", "grade_value", "remarks"]
        widgets = {
            "student": forms.Select(attrs={"class": "input"}),
            "prospectus_item": forms.Select(attrs={"class": "input"}),
            "school_year": TEXT_WIDGET,
            "grade_value": forms.Select(attrs={"class": "input"}),
            "remarks": TEXT_WIDGET,
        }


class StudentSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Search",
        widget=forms.TextInput(attrs={"placeholder": "Student ID, Last / First / Middle Name..."}),
    )
    program = forms.ModelChoiceField(queryset=Program.objects.all(), required=False, label="Course / Program")
    section = forms.CharField(required=False)
    year_level = forms.ChoiceField(choices=[("", "Any Year Level")] + YEAR_LEVEL_CHOICES, required=False)
    academic_year = forms.CharField(required=False, label="Academic Year")
    status = forms.ChoiceField(choices=[("", "Any Status")] + STATUS_CHOICES, required=False)
