import csv
from datetime import date

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Max, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AdminLoginForm, AttendanceForm, ExamMarkForm, StudentForm
from .models import Attendance, ExamMark, Student


class AdminLoginView(LoginView):
    """College admin login view."""

    template_name = 'students/login.html'
    authentication_form = AdminLoginForm
    redirect_authenticated_user = True


@login_required
@require_POST
def admin_logout(request):
    """Log out the current administrator."""
    logout(request)
    messages.info(request, 'You have been signed out successfully.')
    return redirect('login')


def _filter_students(request):
    """Apply shared search and filter query params to Student queryset."""
    qs = Student.objects.all()
    q = request.GET.get('q', '').strip()
    department = request.GET.get('department', '').strip()
    semester = request.GET.get('semester', '').strip()
    gender = request.GET.get('gender', '').strip()
    status = request.GET.get('status', '').strip()

    if q:
        qs = qs.filter(
            Q(student_id__icontains=q)
            | Q(roll_number__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
        )
    if department:
        qs = qs.filter(department=department)
    if semester:
        try:
            qs = qs.filter(semester=int(semester))
        except ValueError:
            pass
    if gender:
        qs = qs.filter(gender=gender)
    if status:
        qs = qs.filter(status=status)

    filters = {
        'q': q,
        'department': department,
        'semester': semester,
        'gender': gender,
        'status': status,
    }
    return qs, filters


def _filter_attendance(request):
    """Apply shared filters to Attendance queryset."""
    qs = Attendance.objects.select_related('student').all()
    q = request.GET.get('q', '').strip()
    department = request.GET.get('department', '').strip()
    status = request.GET.get('status', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if q:
        qs = qs.filter(
            Q(student__student_id__icontains=q)
            | Q(student__roll_number__icontains=q)
            | Q(student__first_name__icontains=q)
            | Q(student__last_name__icontains=q)
        )
    if department:
        qs = qs.filter(student__department=department)
    if status:
        qs = qs.filter(status=status)
    if date_from:
        qs = qs.filter(date__gte=date_from)
    if date_to:
        qs = qs.filter(date__lte=date_to)

    filters = {
        'q': q,
        'department': department,
        'status': status,
        'date_from': date_from,
        'date_to': date_to,
    }
    return qs, filters


def _filter_marks(request):
    """Apply shared filters to ExamMark queryset."""
    qs = ExamMark.objects.select_related('student').all()
    q = request.GET.get('q', '').strip()
    department = request.GET.get('department', '').strip()
    exam_name = request.GET.get('exam_name', '').strip()
    grade = request.GET.get('grade', '').strip()

    if q:
        qs = qs.filter(
            Q(student__student_id__icontains=q)
            | Q(student__roll_number__icontains=q)
            | Q(student__first_name__icontains=q)
            | Q(student__last_name__icontains=q)
            | Q(subject__icontains=q)
        )
    if department:
        qs = qs.filter(student__department=department)
    if exam_name:
        qs = qs.filter(exam_name=exam_name)
    if grade:
        qs = qs.filter(grade=grade)

    filters = {
        'q': q,
        'department': department,
        'exam_name': exam_name,
        'grade': grade,
    }
    return qs, filters


def _build_attendance_trend(limit=7):
    """Build chronological attendance trend data for Chart.js."""
    recent_dates = list(
        Attendance.objects.values_list('date', flat=True)
        .distinct()
        .order_by('-date')[:limit]
    )
    recent_dates.reverse()
    labels = [d.strftime('%b %d') for d in recent_dates]
    present_counts = []
    absent_counts = []
    late_counts = []
    for d in recent_dates:
        day_qs = Attendance.objects.filter(date=d)
        present_counts.append(day_qs.filter(status='Present').count())
        absent_counts.append(day_qs.filter(status='Absent').count())
        late_counts.append(day_qs.filter(status='Late').count())
    return {
        'labels': labels,
        'present': present_counts,
        'absent': absent_counts,
        'late': late_counts,
    }


@login_required
def dashboard(request):
    """Main administration dashboard showing live database KPIs and charts."""
    total_students = Student.objects.count()
    male_students = Student.objects.filter(gender='Male').count()
    female_students = Student.objects.filter(gender='Female').count()
    other_students = Student.objects.filter(gender='Other').count()
    active_students = Student.objects.filter(status='Active').count()

    avg_marks_raw = ExamMark.objects.aggregate(avg=Avg('percentage'))['avg']
    avg_marks = round(float(avg_marks_raw), 1) if avg_marks_raw is not None else 0.0
    total_marks_count = ExamMark.objects.count()

    total_attendance = Attendance.objects.count()
    present_attendance = Attendance.objects.filter(status='Present').count()
    late_attendance = Attendance.objects.filter(status='Late').count()
    absent_attendance = Attendance.objects.filter(status='Absent').count()
    attendance_percentage = (
        round((present_attendance / total_attendance) * 100, 1)
        if total_attendance > 0
        else 0.0
    )

    recent_students = Student.objects.all()[:6]

    # Department breakdown for chart
    dept_rows = (
        Student.objects.values('department')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    dept_labels = [row['department'] for row in dept_rows]
    dept_counts = [row['count'] for row in dept_rows]
    dept_avg_marks = []
    for dept in dept_labels:
        dept_avg = ExamMark.objects.filter(student__department=dept).aggregate(
            avg=Avg('percentage')
        )['avg']
        dept_avg_marks.append(round(float(dept_avg), 1) if dept_avg is not None else 0.0)

    # Grade distribution
    grade_order = ['A+', 'A', 'B+', 'B', 'C', 'D', 'F']
    grade_counts_map = {
        row['grade']: row['count']
        for row in ExamMark.objects.values('grade').annotate(count=Count('id'))
    }
    grade_counts = [grade_counts_map.get(g, 0) for g in grade_order]

    chart_data = {
        'attendance_trend': _build_attendance_trend(limit=7),
        'gender_breakdown': {
            'labels': ['Male', 'Female', 'Other'],
            'counts': [male_students, female_students, other_students],
        },
        'department_stats': {
            'labels': dept_labels,
            'counts': dept_counts,
            'avg_marks': dept_avg_marks,
        },
        'grade_distribution': {
            'labels': grade_order,
            'counts': grade_counts,
        },
    }

    context = {
        'total_students': total_students,
        'male_students': male_students,
        'female_students': female_students,
        'other_students': other_students,
        'active_students': active_students,
        'avg_marks': avg_marks,
        'total_marks_count': total_marks_count,
        'total_attendance': total_attendance,
        'present_attendance': present_attendance,
        'late_attendance': late_attendance,
        'absent_attendance': absent_attendance,
        'attendance_percentage': attendance_percentage,
        'recent_students': recent_students,
        'chart_data': chart_data,
    }
    return render(request, 'students/dashboard.html', context)


@login_required
def student_list(request):
    """Searchable, filterable, paginated student directory."""
    qs, filters = _filter_students(request)
    paginator = Paginator(qs, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    student_rows = []
    for student in page_obj.object_list:
        student_rows.append({
            'student': student,
            'att': student.attendance_summary(),
            'marks': student.marks_summary(),
        })

    context = {
        'page_obj': page_obj,
        'student_rows': student_rows,
        'filters': filters,
        'total_filtered': qs.count(),
        'departments': Student.DEPARTMENT_CHOICES,
        'semesters': Student.SEMESTER_CHOICES,
        'genders': Student.GENDER_CHOICES,
        'statuses': Student.STATUS_CHOICES,
    }
    return render(request, 'students/student_list.html', context)


@login_required
def student_create(request):
    """Register a new student."""
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student "{student.full_name}" ({student.student_id}) registered successfully.')
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html', {'form': form, 'is_edit': False})


@login_required
def student_detail(request, pk):
    """Detailed student profile with attendance history, exam marks, and analytics."""
    student = get_object_or_404(Student, pk=pk)
    att_summary = student.attendance_summary()
    marks_summary = student.marks_summary()
    attendance_records = student.attendance_records.all()[:20]
    exam_marks = student.exam_marks.all()

    profile_chart_data = {
        'attendance': {
            'labels': ['Present', 'Absent', 'Late'],
            'counts': [att_summary['present'], att_summary['absent'], att_summary['late']],
        },
        'marks': {
            'labels': [f'{m.subject} ({m.exam_name})' for m in exam_marks[:10]][::-1],
            'percentages': [float(m.percentage) for m in exam_marks[:10]][::-1],
        },
    }

    context = {
        'student': student,
        'att_summary': att_summary,
        'marks_summary': marks_summary,
        'attendance_records': attendance_records,
        'exam_marks': exam_marks,
        'profile_chart_data': profile_chart_data,
        'quick_attendance_form': AttendanceForm(initial={'student': student, 'date': timezone.localdate()}),
        'quick_mark_form': ExamMarkForm(initial={'student': student, 'exam_date': timezone.localdate()}),
    }
    return render(request, 'students/student_detail.html', context)


@login_required
def student_update(request, pk):
    """Update an existing student's details."""
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student "{student.full_name}" updated successfully.')
            return redirect('student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student)
    return render(
        request,
        'students/student_form.html',
        {'form': form, 'student': student, 'is_edit': True},
    )


@login_required
def student_delete(request, pk):
    """Confirm and delete a student record."""
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.full_name
        sid = student.student_id
        student.delete()
        messages.success(request, f'Student "{name}" ({sid}) and related records have been deleted.')
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})


@login_required
def attendance_list(request):
    """Manage bulk daily attendance, view attendance logs, and display attendance analytics."""
    mark_date_str = request.GET.get('mark_date') or request.POST.get('mark_date') or timezone.localdate().isoformat()
    try:
        mark_date = date.fromisoformat(mark_date_str)
    except ValueError:
        mark_date = timezone.localdate()
        mark_date_str = mark_date.isoformat()

    mark_dept = (request.GET.get('mark_dept') or request.POST.get('mark_dept') or '').strip()
    mark_sem = (request.GET.get('mark_sem') or request.POST.get('mark_sem') or '').strip()

    bulk_students_qs = Student.objects.filter(status='Active').order_by('roll_number')
    if mark_dept:
        bulk_students_qs = bulk_students_qs.filter(department=mark_dept)
    if mark_sem:
        try:
            bulk_students_qs = bulk_students_qs.filter(semester=int(mark_sem))
        except ValueError:
            pass

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'bulk_mark':
            saved_count = 0
            valid_statuses = {'Present', 'Absent', 'Late'}
            for student in bulk_students_qs:
                status_val = request.POST.get(f'status_{student.id}')
                if status_val in valid_statuses:
                    remarks_val = request.POST.get(f'remarks_{student.id}', '').strip()[:200]
                    Attendance.objects.update_or_create(
                        student=student,
                        date=mark_date,
                        defaults={'status': status_val, 'remarks': remarks_val},
                    )
                    saved_count += 1
            messages.success(
                request,
                f'Attendance saved for {saved_count} student(s) on {mark_date.strftime("%b %d, %Y")}.',
            )
            return redirect(
                f'{request.path}?mark_date={mark_date_str}&mark_dept={mark_dept}&mark_sem={mark_sem}'
            )

        if action == 'single_mark':
            single_form = AttendanceForm(request.POST)
            if single_form.is_valid():
                cd = single_form.cleaned_data
                Attendance.objects.update_or_create(
                    student=cd['student'],
                    date=cd['date'],
                    defaults={'status': cd['status'], 'remarks': cd['remarks']},
                )
                messages.success(
                    request,
                    f'Attendance recorded for {cd["student"].full_name} on {cd["date"]}.',
                )
                next_url = request.POST.get('next')
                return redirect(next_url or 'attendance_list')
            messages.error(request, 'Please correct the errors in the attendance form.')
    else:
        single_form = AttendanceForm(initial={'date': mark_date})

    existing_map = {
        rec.student_id: rec
        for rec in Attendance.objects.filter(date=mark_date, student__in=bulk_students_qs)
    }
    bulk_rows = [
        {
            'student': s,
            'existing': existing_map.get(s.id),
            'current_status': existing_map[s.id].status if s.id in existing_map else 'Present',
            'current_remarks': existing_map[s.id].remarks if s.id in existing_map else '',
        }
        for s in bulk_students_qs
    ]

    log_qs, filters = _filter_attendance(request)
    paginator = Paginator(log_qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    # Analytics summary
    total_logs = log_qs.count()
    present_logs = log_qs.filter(status='Present').count()
    absent_logs = log_qs.filter(status='Absent').count()
    late_logs = log_qs.filter(status='Late').count()
    overall_rate = round((present_logs / total_logs) * 100, 1) if total_logs > 0 else 0.0

    dept_labels = []
    dept_rates = []
    for dept_code, _ in Student.DEPARTMENT_CHOICES:
        dept_qs = Attendance.objects.filter(student__department=dept_code)
        d_total = dept_qs.count()
        if d_total > 0:
            d_present = dept_qs.filter(status='Present').count()
            dept_labels.append(dept_code)
            dept_rates.append(round((d_present / d_total) * 100, 1))

    att_chart_data = {
        'trend': _build_attendance_trend(limit=10),
        'status_breakdown': {
            'labels': ['Present', 'Absent', 'Late'],
            'counts': [present_logs, absent_logs, late_logs],
        },
        'department_rates': {
            'labels': dept_labels,
            'rates': dept_rates,
        },
    }

    context = {
        'mark_date': mark_date_str,
        'mark_dept': mark_dept,
        'mark_sem': mark_sem,
        'bulk_rows': bulk_rows,
        'single_form': single_form,
        'page_obj': page_obj,
        'filters': filters,
        'total_logs': total_logs,
        'present_logs': present_logs,
        'absent_logs': absent_logs,
        'late_logs': late_logs,
        'overall_rate': overall_rate,
        'att_chart_data': att_chart_data,
        'departments': Student.DEPARTMENT_CHOICES,
        'semesters': Student.SEMESTER_CHOICES,
        'statuses': Attendance.ATTENDANCE_STATUS_CHOICES,
    }
    return render(request, 'students/attendance_list.html', context)


@login_required
@require_POST
def attendance_delete(request, pk):
    """Delete an attendance entry."""
    record = get_object_or_404(Attendance, pk=pk)
    record.delete()
    messages.success(request, 'Attendance record deleted.')
    return redirect(request.POST.get('next') or 'attendance_list')


@login_required
def marks_list(request):
    """View, filter, and record examination marks with automatic percentage calculation."""
    qs, filters = _filter_marks(request)
    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    agg = qs.aggregate(avg_pct=Avg('percentage'), max_pct=Max('percentage'))
    avg_pct = round(float(agg['avg_pct']), 1) if agg['avg_pct'] is not None else 0.0
    max_pct = round(float(agg['max_pct']), 1) if agg['max_pct'] is not None else 0.0
    total_entries = qs.count()
    passed_entries = qs.filter(percentage__gte=40).count()
    pass_rate = round((passed_entries / total_entries) * 100, 1) if total_entries > 0 else 0.0

    exam_names = list(
        ExamMark.objects.values_list('exam_name', flat=True).distinct().order_by('exam_name')
    )

    grade_order = ['A+', 'A', 'B+', 'B', 'C', 'D', 'F']
    grade_map = {
        row['grade']: row['count']
        for row in qs.values('grade').annotate(count=Count('id'))
    }
    subject_rows = (
        qs.values('subject')
        .annotate(avg=Avg('percentage'))
        .order_by('-avg')[:8]
    )

    marks_chart_data = {
        'grades': {
            'labels': grade_order,
            'counts': [grade_map.get(g, 0) for g in grade_order],
        },
        'subjects': {
            'labels': [r['subject'] for r in subject_rows],
            'averages': [round(float(r['avg']), 1) for r in subject_rows],
        },
    }

    context = {
        'page_obj': page_obj,
        'filters': filters,
        'total_entries': total_entries,
        'avg_pct': avg_pct,
        'max_pct': max_pct,
        'pass_rate': pass_rate,
        'exam_names': exam_names,
        'departments': Student.DEPARTMENT_CHOICES,
        'grades': grade_order,
        'marks_chart_data': marks_chart_data,
        'quick_form': ExamMarkForm(initial={'exam_date': timezone.localdate()}),
    }
    return render(request, 'students/marks_list.html', context)


@login_required
def mark_create(request):
    """Create a new exam mark record."""
    if request.method == 'POST':
        form = ExamMarkForm(request.POST)
        if form.is_valid():
            mark = form.save()
            messages.success(
                request,
                f'Saved {mark.subject} marks for {mark.student.full_name} ({mark.percentage}%, Grade {mark.grade}).',
            )
            next_url = request.POST.get('next')
            return redirect(next_url or 'marks_list')
    else:
        initial = {'exam_date': timezone.localdate()}
        student_id = request.GET.get('student')
        if student_id:
            initial['student'] = student_id
        form = ExamMarkForm(initial=initial)
    return render(request, 'students/mark_form.html', {'form': form, 'is_edit': False})


@login_required
def mark_update(request, pk):
    """Update an existing exam mark record."""
    mark = get_object_or_404(ExamMark, pk=pk)
    if request.method == 'POST':
        form = ExamMarkForm(request.POST, instance=mark)
        if form.is_valid():
            mark = form.save()
            messages.success(
                request,
                f'Updated {mark.subject} marks for {mark.student.full_name} ({mark.percentage}%, Grade {mark.grade}).',
            )
            return redirect('marks_list')
    else:
        form = ExamMarkForm(instance=mark)
    return render(request, 'students/mark_form.html', {'form': form, 'mark': mark, 'is_edit': True})


@login_required
@require_POST
def mark_delete(request, pk):
    """Delete an exam mark entry."""
    mark = get_object_or_404(ExamMark, pk=pk)
    mark.delete()
    messages.success(request, 'Examination mark record deleted.')
    return redirect(request.POST.get('next') or 'marks_list')


@login_required
def reports_dashboard(request):
    """Dedicated reports center for generating and exporting CSV reports."""
    students_qs, filters = _filter_students(request)
    preview_rows = [
        {
            'student': s,
            'att': s.attendance_summary(),
            'marks': s.marks_summary(),
        }
        for s in students_qs[:25]
    ]
    context = {
        'preview_rows': preview_rows,
        'total_matching': students_qs.count(),
        'filters': filters,
        'departments': Student.DEPARTMENT_CHOICES,
        'semesters': Student.SEMESTER_CHOICES,
        'genders': Student.GENDER_CHOICES,
        'statuses': Student.STATUS_CHOICES,
        'total_attendance_records': Attendance.objects.count(),
        'total_mark_records': ExamMark.objects.count(),
    }
    return render(request, 'students/reports.html', context)


@login_required
def export_students_csv(request):
    """Export filtered student summary report (with attendance % and marks %) as CSV."""
    qs, _ = _filter_students(request)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="student_summary_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Student ID',
        'Roll Number',
        'Full Name',
        'Gender',
        'Email',
        'Phone',
        'Department',
        'Semester',
        'Status',
        'Admission Date',
        'Attendance Days',
        'Present Days',
        'Attendance %',
        'Exams Taken',
        'Overall Marks %',
        'Overall Grade',
    ])

    for student in qs:
        att = student.attendance_summary()
        marks = student.marks_summary()
        writer.writerow([
            student.student_id,
            student.roll_number,
            student.full_name,
            student.gender,
            student.email,
            student.phone,
            student.department,
            student.semester,
            student.status,
            student.admission_date.isoformat(),
            att['total'],
            att['present'],
            f"{att['percentage']:.1f}%",
            marks['count'],
            f"{marks['average_percentage']:.1f}%",
            marks['grade'],
        ])
    return response


@login_required
def export_attendance_csv(request):
    """Export filtered attendance logs as CSV."""
    qs, _ = _filter_attendance(request)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Date',
        'Student ID',
        'Roll Number',
        'Student Name',
        'Department',
        'Semester',
        'Status',
        'Remarks',
    ])
    for rec in qs:
        writer.writerow([
            rec.date.isoformat(),
            rec.student.student_id,
            rec.student.roll_number,
            rec.student.full_name,
            rec.student.department,
            rec.student.semester,
            rec.status,
            rec.remarks,
        ])
    return response


@login_required
def export_marks_csv(request):
    """Export filtered examination marks with percentage and grade as CSV."""
    qs, _ = _filter_marks(request)
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="examination_marks_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Exam Date',
        'Exam Name',
        'Subject',
        'Student ID',
        'Roll Number',
        'Student Name',
        'Department',
        'Marks Obtained',
        'Max Marks',
        'Percentage',
        'Grade',
        'Remarks',
    ])
    for mark in qs:
        writer.writerow([
            mark.exam_date.isoformat(),
            mark.exam_name,
            mark.subject,
            mark.student.student_id,
            mark.student.roll_number,
            mark.student.full_name,
            mark.student.department,
            mark.marks_obtained,
            mark.max_marks,
            f'{mark.percentage}%',
            mark.grade,
            mark.remarks,
        ])
    return response


@login_required
def export_student_profile_csv(request, pk):
    """Export an individual student's complete profile, attendance, and exam report."""
    student = get_object_or_404(Student, pk=pk)
    att = student.attendance_summary()
    marks = student.marks_summary()

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = (
        f'attachment; filename="{student.student_id}_report.csv"'
    )

    writer = csv.writer(response)
    writer.writerow(['STUDENT ACADEMIC REPORT'])
    writer.writerow(['Student ID', student.student_id])
    writer.writerow(['Roll Number', student.roll_number])
    writer.writerow(['Full Name', student.full_name])
    writer.writerow(['Gender', student.gender])
    writer.writerow(['Email', student.email])
    writer.writerow(['Department', student.department])
    writer.writerow(['Semester', student.semester])
    writer.writerow(['Status', student.status])
    writer.writerow(['Attendance Percentage', f"{att['percentage']:.1f}% ({att['present']}/{att['total']} Present)"])
    writer.writerow(['Overall Marks Percentage', f"{marks['average_percentage']:.1f}%", 'Overall Grade', marks['grade']])
    writer.writerow([])

    writer.writerow(['EXAMINATION MARKS'])
    writer.writerow(['Exam Date', 'Exam Name', 'Subject', 'Marks Obtained', 'Max Marks', 'Percentage', 'Grade', 'Remarks'])
    for m in student.exam_marks.all():
        writer.writerow([
            m.exam_date.isoformat(),
            m.exam_name,
            m.subject,
            m.marks_obtained,
            m.max_marks,
            f'{m.percentage}%',
            m.grade,
            m.remarks,
        ])
    writer.writerow([])

    writer.writerow(['ATTENDANCE RECORDS'])
    writer.writerow(['Date', 'Status', 'Remarks'])
    for a in student.attendance_records.all():
        writer.writerow([a.date.isoformat(), a.status, a.remarks])

    return response
