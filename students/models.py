from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.utils import timezone


def compute_grade(percentage: float) -> str:
    """Return letter grade for a given percentage score."""
    if percentage >= 90:
        return 'A+'
    if percentage >= 80:
        return 'A'
    if percentage >= 70:
        return 'B+'
    if percentage >= 60:
        return 'B'
    if percentage >= 50:
        return 'C'
    if percentage >= 40:
        return 'D'
    return 'F'


class Student(models.Model):
    """Represents a registered college student."""

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    DEPARTMENT_CHOICES = [
        ('Computer Science', 'Computer Science'),
        ('Information Technology', 'Information Technology'),
        ('Electronics & Comm.', 'Electronics & Comm.'),
        ('Mechanical Engineering', 'Mechanical Engineering'),
        ('Civil Engineering', 'Civil Engineering'),
        ('Business Administration', 'Business Administration'),
    ]

    SEMESTER_CHOICES = [(i, f'Semester {i}') for i in range(1, 9)]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('Graduated', 'Graduated'),
    ]

    student_id = models.CharField(
        max_length=20,
        unique=True,
        help_text='Unique college student ID (e.g. STU2026001)',
    )
    roll_number = models.CharField(
        max_length=20,
        unique=True,
        help_text='Unique academic roll number (e.g. CS26-001)',
    )
    first_name = models.CharField(max_length=60)
    last_name = models.CharField(max_length=60)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)
    department = models.CharField(max_length=60, choices=DEPARTMENT_CHOICES)
    semester = models.PositiveSmallIntegerField(choices=SEMESTER_CHOICES, default=1)
    admission_date = models.DateField(default=timezone.localdate)
    guardian_name = models.CharField(max_length=100, blank=True)
    guardian_phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at', 'roll_number']

    def __str__(self) -> str:
        return f'{self.student_id} - {self.full_name} ({self.roll_number})'

    @property
    def full_name(self) -> str:
        return f'{self.first_name} {self.last_name}'.strip()

    @property
    def initials(self) -> str:
        first = self.first_name[:1].upper() if self.first_name else ''
        last = self.last_name[:1].upper() if self.last_name else ''
        return f'{first}{last}' or 'ST'

    def attendance_summary(self) -> dict:
        """Compute attendance counts and present percentage from recorded entries."""
        records = self.attendance_records.all()
        total = records.count()
        present = records.filter(status='Present').count()
        absent = records.filter(status='Absent').count()
        late = records.filter(status='Late').count()
        percentage = round((present / total) * 100, 1) if total > 0 else 0.0
        return {
            'total': total,
            'present': present,
            'absent': absent,
            'late': late,
            'percentage': percentage,
        }

    def marks_summary(self) -> dict:
        """Compute total marks, weighted percentage, and overall grade."""
        agg = self.exam_marks.aggregate(
            total_obtained=Sum('marks_obtained'),
            total_max=Sum('max_marks'),
        )
        count = self.exam_marks.count()
        total_obtained = agg['total_obtained'] or Decimal('0')
        total_max = agg['total_max'] or Decimal('0')
        if total_max > 0:
            avg_pct = float(
                ((total_obtained / total_max) * Decimal('100')).quantize(
                    Decimal('0.1'), rounding=ROUND_HALF_UP
                )
            )
            grade = compute_grade(avg_pct)
        else:
            avg_pct = 0.0
            grade = 'N/A'
        return {
            'count': count,
            'total_obtained': total_obtained,
            'total_max': total_max,
            'average_percentage': avg_pct,
            'grade': grade,
        }


class Attendance(models.Model):
    """Daily attendance entry for a student."""

    ATTENDANCE_STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendance_records',
    )
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(
        max_length=10,
        choices=ATTENDANCE_STATUS_CHOICES,
        default='Present',
    )
    remarks = models.CharField(max_length=200, blank=True)
    recorded_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'date')
        ordering = ['-date', 'student__roll_number']

    def __str__(self) -> str:
        return f'{self.student.roll_number} | {self.date} | {self.status}'


class ExamMark(models.Model):
    """Examination mark entry with automatic percentage and grade calculation."""

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='exam_marks',
    )
    exam_name = models.CharField(max_length=80)
    subject = models.CharField(max_length=80)
    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
    )
    max_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=Decimal('100'),
        validators=[MinValueValidator(Decimal('1'))],
    )
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        editable=False,
        default=Decimal('0.00'),
    )
    grade = models.CharField(max_length=3, editable=False, default='F')
    exam_date = models.DateField(default=timezone.localdate)
    remarks = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-exam_date', '-created_at']

    def __str__(self) -> str:
        return f'{self.student.roll_number} | {self.subject} ({self.exam_name}): {self.percentage}%'

    def clean(self):
        super().clean()
        if self.max_marks is not None and self.max_marks <= 0:
            raise ValidationError({'max_marks': 'Maximum marks must be greater than zero.'})
        if (
            self.marks_obtained is not None
            and self.max_marks is not None
            and self.marks_obtained > self.max_marks
        ):
            raise ValidationError(
                {'marks_obtained': 'Marks obtained cannot exceed maximum marks.'}
            )

    def save(self, *args, **kwargs):
        if self.max_marks and self.max_marks > 0:
            pct = (Decimal(self.marks_obtained) / Decimal(self.max_marks)) * Decimal('100')
            self.percentage = pct.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            self.grade = compute_grade(float(self.percentage))
        super().save(*args, **kwargs)
