from django import forms

from .models import Course, Enrollment, Student


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css_class = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs["class"] = css_class
            if field.required:
                field.widget.attrs["required"] = True


class StudentForm(StyledModelForm):
    gender = forms.ChoiceField(
        choices=(("", "Select gender"), ("Male", "Male"), ("Female", "Female"), ("Other", "Other")),
        required=False,
    )

    class Meta:
        model = Student
        fields = (
            "student_name",
            "email",
            "phone",
            "date_of_birth",
            "gender",
            "address",
            "admission_date",
            "student_status",
        )
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "admission_date": forms.DateInput(attrs={"type": "date"}),
            "address": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["student_status"].required = True
        self.fields["student_status"].widget.attrs["required"] = True


class CourseForm(StyledModelForm):
    class Meta:
        model = Course
        fields = ("course_name", "course_code", "description", "duration", "course_fee")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "course_fee": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course_fee"].required = True
        self.fields["course_fee"].widget.attrs["required"] = True


class EnrollmentForm(StyledModelForm):
    class Meta:
        model = Enrollment
        fields = ("student", "course", "enrollment_date", "enrollment_status")
        widgets = {
            "enrollment_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["student"].queryset = Student.objects.order_by("student_name")
        self.fields["course"].queryset = Course.objects.order_by("course_name")
        self.fields["enrollment_status"].required = True
        self.fields["enrollment_status"].widget.attrs["required"] = True
