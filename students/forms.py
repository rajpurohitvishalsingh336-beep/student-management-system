from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Attendance, ExamMark, Student


class BootstrapFormMixin:
    """Apply consistent Bootstrap 5 form classes to all fields."""

    def _apply_bootstrap_classes(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                existing = widget.attrs.get('class', '')
                widget.attrs['class'] = f'{existing} form-select'.strip()
            elif isinstance(widget, forms.CheckboxInput):
                existing = widget.attrs.get('class', '')
                widget.attrs['class'] = f'{existing} form-check-input'.strip()
            else:
                existing = widget.attrs.get('class', '')
                widget.attrs['class'] = f'{existing} form-control'.strip()


class AdminLoginForm(BootstrapFormMixin, AuthenticationForm):
    """Styled login form for college administrators."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'Enter admin username'
        self.fields['password'].widget.attrs['placeholder'] = 'Enter password'
        self._apply_bootstrap_classes()


class StudentForm(BootstrapFormMixin, forms.ModelForm):
    """Form for registering and updating student details."""

    class Meta:
        model = Student
        fields = [
            'student_id',
            'roll_number',
            'first_name',
            'last_name',
            'email',
            'phone',
            'gender',
            'date_of_birth',
            'department',
            'semester',
            'admission_date',
            'status',
            'guardian_name',
            'guardian_phone',
            'address',
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'admission_date': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'student_id': 'e.g. STU2026001',
            'roll_number': 'e.g. CS26-001',
            'first_name': 'First name',
            'last_name': 'Last name',
            'email': 'student@college.edu',
            'phone': '+91 98765 43210',
            'guardian_name': 'Parent / Guardian name',
            'guardian_phone': 'Guardian contact number',
            'address': 'Residential address',
        }
        for name, text in placeholders.items():
            if name in self.fields:
                self.fields[name].widget.attrs['placeholder'] = text
        self._apply_bootstrap_classes()


class AttendanceForm(BootstrapFormMixin, forms.ModelForm):
    """Form for recording or updating a single student's attendance."""

    class Meta:
        model = Attendance
        fields = ['student', 'date', 'status', 'remarks']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.TextInput(attrs={'placeholder': 'Optional note (e.g. Medical leave)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()


class ExamMarkForm(BootstrapFormMixin, forms.ModelForm):
    """Form for recording and updating student examination marks."""

    class Meta:
        model = ExamMark
        fields = [
            'student',
            'exam_name',
            'subject',
            'marks_obtained',
            'max_marks',
            'exam_date',
            'remarks',
        ]
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
            'marks_obtained': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'max_marks': forms.NumberInput(attrs={'step': '0.01', 'min': '1'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['exam_name'].widget.attrs['placeholder'] = 'e.g. Mid-Term 2026'
        self.fields['subject'].widget.attrs['placeholder'] = 'e.g. Data Structures'
        self.fields['remarks'].widget.attrs['placeholder'] = 'Optional remarks'
        self._apply_bootstrap_classes()
