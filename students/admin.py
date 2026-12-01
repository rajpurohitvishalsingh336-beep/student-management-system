from django.contrib import admin

from .models import Attendance, ExamMark, Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'student_id',
        'roll_number',
        'full_name',
        'gender',
        'department',
        'semester',
        'status',
        'admission_date',
    )
    list_filter = ('department', 'semester', 'gender', 'status')
    search_fields = ('student_id', 'roll_number', 'first_name', 'last_name', 'email')
    ordering = ('-created_at',)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'status', 'remarks', 'recorded_at')
    list_filter = ('status', 'date', 'student__department')
    search_fields = ('student__student_id', 'student__roll_number', 'student__first_name', 'student__last_name')
    date_hierarchy = 'date'


@admin.register(ExamMark)
class ExamMarkAdmin(admin.ModelAdmin):
    list_display = (
        'student',
        'exam_name',
        'subject',
        'marks_obtained',
        'max_marks',
        'percentage',
        'grade',
        'exam_date',
    )
    list_filter = ('exam_name', 'grade', 'student__department')
    search_fields = ('student__student_id', 'student__roll_number', 'student__first_name', 'subject', 'exam_name')
    readonly_fields = ('percentage', 'grade')
