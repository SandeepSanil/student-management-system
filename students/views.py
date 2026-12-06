from django.contrib import messages
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .forms import CourseForm, EnrollmentForm, StudentForm
from .models import Course, Enrollment, Student


def _page(request, queryset, per_page=10):
    return Paginator(queryset, per_page).get_page(request.GET.get("page"))


def dashboard(request):
    course_counts = Course.objects.annotate(
        student_count=Count(
            "enrollments",
            filter=Q(enrollments__enrollment_status="Enrolled"),
            distinct=True,
        )
    ).order_by("course_name", "course_id")
    context = {
        "total_students": Student.objects.count(),
        "total_courses": Course.objects.count(),
        "total_enrollments": Enrollment.objects.count(),
        "active_students": Student.objects.filter(student_status="Active").count(),
        "inactive_students": Student.objects.filter(student_status="Inactive").count(),
        "recent_students": Student.objects.order_by("-created_at", "-student_id")[:5],
        "recent_enrollments": Enrollment.objects.select_related(
            "student", "course"
        ).order_by("-enrollment_date", "-enrollment_id")[:5],
        "course_counts": course_counts,
    }
    return render(request, "students/dashboard.html", context)


def student_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    students = Student.objects.all()
    if query:
        students = students.filter(
            Q(student_name__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
        )
    if status in {"Active", "Inactive"}:
        students = students.filter(student_status=status)
    return render(
        request,
        "students/student_list.html",
        {"page_obj": _page(request, students), "query": query, "status": status},
    )


def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    enrollments = student.enrollments.select_related("course")
    return render(
        request,
        "students/student_detail.html",
        {"student": student, "enrollments": enrollments},
    )


def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                student = form.save()
        except IntegrityError:
            form.add_error("email", "A student with this email already exists.")
        else:
            messages.success(request, "Student added successfully.")
            return redirect("students:student_detail", pk=student.pk)
    return render(request, "students/student_form.html", {"form": form, "is_edit": False})


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error("email", "A student with this email already exists.")
        else:
            messages.success(request, "Student details updated successfully.")
            return redirect("students:student_detail", pk=student.pk)
    return render(
        request,
        "students/student_form.html",
        {"form": form, "student": student, "is_edit": True},
    )


@require_POST
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if student.enrollments.exists():
        messages.error(request, "This student has enrollment history and cannot be deleted.")
    else:
        try:
            with transaction.atomic():
                student.delete()
        except IntegrityError:
            messages.error(request, "The student could not be deleted because it is in use.")
        else:
            messages.success(request, "Student deleted successfully.")
    return redirect("students:student_list")


def course_list(request):
    query = request.GET.get("q", "").strip()
    courses = Course.objects.annotate(
        student_count=Count(
            "enrollments",
            filter=Q(enrollments__enrollment_status="Enrolled"),
            distinct=True,
        )
    ).order_by("course_name", "course_id")
    if query:
        courses = courses.filter(
            Q(course_name__icontains=query) | Q(course_code__icontains=query)
        )
    return render(
        request,
        "students/course_list.html",
        {"page_obj": _page(request, courses), "query": query},
    )


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    enrollments = course.enrollments.select_related("student")
    return render(
        request,
        "students/course_detail.html",
        {"course": course, "enrollments": enrollments},
    )


def course_create(request):
    form = CourseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                course = form.save()
        except IntegrityError:
            form.add_error(None, "A course with this name or course code already exists.")
        else:
            messages.success(request, "Course added successfully.")
            return redirect("students:course_detail", pk=course.pk)
    return render(request, "students/course_form.html", {"form": form, "is_edit": False})


def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, "A course with this name or course code already exists.")
        else:
            messages.success(request, "Course updated successfully.")
            return redirect("students:course_detail", pk=course.pk)
    return render(
        request,
        "students/course_form.html",
        {"form": form, "course": course, "is_edit": True},
    )


@require_POST
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if course.enrollments.exists():
        messages.error(request, "This course has enrollments and cannot be deleted.")
    else:
        try:
            with transaction.atomic():
                course.delete()
        except IntegrityError:
            messages.error(request, "The course could not be deleted because it is in use.")
        else:
            messages.success(request, "Course deleted successfully.")
    return redirect("students:course_list")


def enrollment_list(request):
    course_id = request.GET.get("course", "").strip()
    status = request.GET.get("status", "").strip()
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()
    enrollments = Enrollment.objects.select_related("student", "course")
    if course_id.isdigit():
        enrollments = enrollments.filter(course_id=course_id)
    if status in {choice[0] for choice in Enrollment.STATUS_CHOICES}:
        enrollments = enrollments.filter(enrollment_status=status)
    parsed_from = parse_date(date_from) if date_from else None
    parsed_to = parse_date(date_to) if date_to else None
    if date_from and parsed_from is None:
        messages.error(request, "Enter a valid start date.")
        date_from = ""
    if date_to and parsed_to is None:
        messages.error(request, "Enter a valid end date.")
        date_to = ""
    if parsed_from and parsed_to and parsed_from > parsed_to:
        messages.error(request, "The start date must be on or before the end date.")
        date_from = ""
        date_to = ""
    if parsed_from and date_from:
        enrollments = enrollments.filter(enrollment_date__gte=parsed_from)
    if parsed_to and date_to:
        enrollments = enrollments.filter(enrollment_date__lte=parsed_to)
    return render(
        request,
        "students/enrollment_list.html",
        {
            "page_obj": _page(request, enrollments),
            "courses": Course.objects.order_by("course_name"),
            "selected_course": course_id,
            "selected_status": status,
            "status_choices": Enrollment.STATUS_CHOICES,
            "date_from": date_from,
            "date_to": date_to,
        },
    )


def enrollment_create(request):
    form = EnrollmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, "This student is already enrolled in that course.")
        else:
            messages.success(request, "Enrollment added successfully.")
            return redirect("students:enrollment_list")
    return render(
        request, "students/enrollment_form.html", {"form": form, "is_edit": False}
    )


def enrollment_update(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    form = EnrollmentForm(request.POST or None, instance=enrollment)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, "This student is already enrolled in that course.")
        else:
            messages.success(request, "Enrollment updated successfully.")
            return redirect("students:enrollment_list")
    return render(
        request,
        "students/enrollment_form.html",
        {"form": form, "is_edit": True, "enrollment": enrollment},
    )


@require_POST
def enrollment_delete(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk)
    enrollment.delete()
    messages.success(request, "Enrollment deleted successfully.")
    return redirect("students:enrollment_list")


def reports(request):
    courses = Course.objects.annotate(
        enrollment_count=Count("enrollments", distinct=True),
        active_enrollment_count=Count(
            "enrollments",
            filter=Q(enrollments__enrollment_status="Enrolled"),
            distinct=True,
        ),
    ).order_by("course_name", "course_id")
    return render(
        request,
        "students/reports.html",
        {
            "total_students": Student.objects.count(),
            "total_courses": Course.objects.count(),
            "total_enrollments": Enrollment.objects.count(),
            "active_students": Student.objects.filter(student_status="Active").count(),
            "inactive_students": Student.objects.filter(student_status="Inactive").count(),
            "courses": courses,
            "recent_students": Student.objects.order_by("-admission_date", "-student_id")[:10],
            "recent_enrollments": Enrollment.objects.select_related(
                "student", "course"
            ).order_by("-enrollment_date", "-enrollment_id")[:10],
        },
    )
