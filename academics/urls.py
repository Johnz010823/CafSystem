from django.urls import path
from . import views, admin_views

app_name = "academics"

urlpatterns = [
    path("", views.home, name="home"),
    path("students/", views.student_search, name="student_search"),
    path("students/<str:student_id>/", views.student_detail, name="student_detail"),
    path("students/<str:student_id>/grades/update/", views.update_grade, name="update_grade"),
    path("students/<str:student_id>/print/", views.student_prospectus_print, name="student_prospectus_print"),

    # ---- Custom admin panel (separate from Django's built-in /admin/) ----
    path("manage/", admin_views.dashboard, name="manage_dashboard"),

    path("manage/programs/", admin_views.program_list, name="manage_program_list"),
    path("manage/programs/add/", admin_views.program_form, name="manage_program_add"),
    path("manage/programs/<int:pk>/edit/", admin_views.program_form, name="manage_program_edit"),
    path("manage/programs/<int:pk>/delete/", admin_views.program_delete, name="manage_program_delete"),

    path("manage/prospectus/", admin_views.prospectus_list, name="manage_prospectus_list"),
    path("manage/prospectus/add/", admin_views.prospectus_form, name="manage_prospectus_add"),
    path("manage/prospectus/<int:pk>/edit/", admin_views.prospectus_form, name="manage_prospectus_edit"),
    path("manage/prospectus/<int:pk>/delete/", admin_views.prospectus_delete, name="manage_prospectus_delete"),

    path("manage/students/", admin_views.manage_student_list, name="manage_student_list"),
    path("manage/students/add/", admin_views.manage_student_form, name="manage_student_add"),
    path("manage/students/<str:student_id>/edit/", admin_views.manage_student_form, name="manage_student_edit"),
    path("manage/students/<str:student_id>/delete/", admin_views.manage_student_delete, name="manage_student_delete"),

    path("manage/grades/add/", admin_views.grade_form, name="manage_grade_add"),
    path("manage/grades/<int:pk>/edit/", admin_views.grade_form, name="manage_grade_edit"),
    path("manage/grades/<int:pk>/delete/", admin_views.grade_delete, name="manage_grade_delete"),
]
