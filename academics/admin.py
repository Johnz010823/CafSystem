from django.contrib import admin
from .models import Program, ProspectusItem, Student, Grade


class ProspectusItemInline(admin.TabularInline):
    model = ProspectusItem
    extra = 0
    fields = ("year_level", "semester", "order", "subject_code", "subject_title", "units", "hours", "prerequisite")
    ordering = ("year_level", "semester", "order")


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "department", "effective_school_year", "max_year_level")
    search_fields = ("code", "name")
    inlines = [ProspectusItemInline]


@admin.register(ProspectusItem)
class ProspectusItemAdmin(admin.ModelAdmin):
    list_display = ("program", "year_level", "semester", "order", "subject_code", "subject_title", "units", "hours")
    list_filter = ("program", "year_level", "semester")
    search_fields = ("subject_code", "subject_title")


class GradeInline(admin.TabularInline):
    model = Grade
    extra = 0
    autocomplete_fields = ["prospectus_item"]
    fields = ("prospectus_item", "school_year", "grade_value", "remarks")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "full_name", "program", "year_level", "section", "status", "academic_year")
    list_filter = ("program", "year_level", "status", "section")
    search_fields = ("student_id", "first_name", "last_name", "middle_name")
    inlines = [GradeInline]

    @admin.action(description="Re-evaluate automatic prospectus progression")
    def reevaluate_progression(self, request, queryset):
        advanced = 0
        for student in queryset:
            if student.evaluate_progression():
                advanced += 1
        self.message_user(request, f"{advanced} student(s) advanced to the next year level.")

    actions = ["reevaluate_progression"]


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("student", "prospectus_item", "school_year", "grade_value", "remarks")
    list_filter = ("school_year", "prospectus_item__program")
    search_fields = ("student__student_id", "student__last_name", "prospectus_item__subject_code")
    autocomplete_fields = ["student", "prospectus_item"]
