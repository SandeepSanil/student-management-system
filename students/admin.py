from django.contrib import admin

from .models import Course, Enrollment, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "student_name", "email", "student_status", "admission_date")
    list_filter = ("student_status", "gender")
    search_fields = ("student_name", "email", "phone")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("course_id", "course_name", "course_code", "duration", "course_fee")
    search_fields = ("course_name", "course_code")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("enrollment_id", "student", "course", "enrollment_date", "enrollment_status")
    list_filter = ("enrollment_status", "course")
    search_fields = ("student__student_name", "course__course_name")
