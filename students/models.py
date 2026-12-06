from django.core.validators import MinValueValidator
from django.db import models


class Student(models.Model):
    STATUS_CHOICES = (
        ("Active", "Active"),
        ("Inactive", "Inactive"),
    )

    student_id = models.AutoField(primary_key=True)
    student_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True, max_length=100)
    phone = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)
    admission_date = models.DateField(blank=True, null=True)
    student_status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, blank=True, null=True, default="Active"
    )
    created_at = models.DateTimeField(blank=True, null=True, auto_now_add=True)

    class Meta:
        managed = False
        db_table = "students"
        ordering = ["student_name", "student_id"]

    def __str__(self):
        return self.student_name


class Course(models.Model):
    course_id = models.AutoField(primary_key=True)
    course_name = models.CharField(unique=True, max_length=100)
    course_code = models.CharField(unique=True, max_length=20)
    description = models.CharField(max_length=255, blank=True, null=True)
    duration = models.CharField(max_length=50, blank=True, null=True)
    course_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
    )
    created_at = models.DateTimeField(blank=True, null=True, auto_now_add=True)

    class Meta:
        managed = False
        db_table = "courses"
        ordering = ["course_name", "course_id"]

    def __str__(self):
        return f"{self.course_code} - {self.course_name}"


class Enrollment(models.Model):
    STATUS_CHOICES = (
        ("Enrolled", "Enrolled"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
    )

    enrollment_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(
        Student, models.DO_NOTHING, related_name="enrollments"
    )
    course = models.ForeignKey(
        Course, models.DO_NOTHING, related_name="enrollments"
    )
    enrollment_date = models.DateField()
    enrollment_status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, blank=True, null=True, default="Enrolled"
    )

    class Meta:
        managed = False
        db_table = "enrollments"
        ordering = ["-enrollment_date", "-enrollment_id"]
        unique_together = (("student", "course"),)

    def __str__(self):
        return f"{self.student} - {self.course}"
