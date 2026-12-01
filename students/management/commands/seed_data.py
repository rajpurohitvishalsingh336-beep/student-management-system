from datetime import timedelta
from decimal import Decimal
import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from students.models import Attendance, ExamMark, Student


class Command(BaseCommand):
    help = 'Seed sample college students, attendance records, exam marks, and an optional admin user.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-admin',
            action='store_true',
            help='Also create a default superuser (admin / Admin@123) if it does not exist.',
        )

    def handle(self, *args, **options):
        if options['create_admin']:
            if not User.objects.filter(username='admin').exists():
                User.objects.create_superuser('admin', 'admin@college.edu', 'Admin@123')
                self.stdout.write(self.style.SUCCESS('Created admin user: admin / Admin@123'))
            else:
                self.stdout.write('Admin user "admin" already exists.')

        sample_students = [
            ('STU2026001', 'CS26-001', 'Aarav', 'Sharma', 'aarav.sharma@college.edu', 'Male', 'Computer Science', 3, 'Active'),
            ('STU2026002', 'CS26-002', 'Priya', 'Patel', 'priya.patel@college.edu', 'Female', 'Computer Science', 3, 'Active'),
            ('STU2026003', 'IT26-001', 'Rohan', 'Verma', 'rohan.verma@college.edu', 'Male', 'Information Technology', 5, 'Active'),
            ('STU2026004', 'IT26-002', 'Ananya', 'Nair', 'ananya.nair@college.edu', 'Female', 'Information Technology', 5, 'Active'),
            ('STU2026005', 'EC26-001', 'Vikram', 'Reddy', 'vikram.reddy@college.edu', 'Male', 'Electronics & Comm.', 4, 'Active'),
            ('STU2026006', 'EC26-002', 'Sneha', 'Kulkarni', 'sneha.kulkarni@college.edu', 'Female', 'Electronics & Comm.', 4, 'Active'),
            ('STU2026007', 'ME26-001', 'Karthik', 'Iyer', 'karthik.iyer@college.edu', 'Male', 'Mechanical Engineering', 6, 'Active'),
            ('STU2026008', 'CE26-001', 'Meera', 'Joshi', 'meera.joshi@college.edu', 'Female', 'Civil Engineering', 2, 'Active'),
            ('STU2026009', 'BA26-001', 'Aditya', 'Mehta', 'aditya.mehta@college.edu', 'Male', 'Business Administration', 2, 'Active'),
            ('STU2026010', 'CS26-003', 'Divya', 'Kapoor', 'divya.kapoor@college.edu', 'Female', 'Computer Science', 7, 'Graduated'),
        ]

        today = timezone.localdate()
        created_students = []
        for idx, row in enumerate(sample_students):
            sid, roll, fn, ln, email, gender, dept, sem, status = row
            student, created = Student.objects.get_or_create(
                student_id=sid,
                defaults={
                    'roll_number': roll,
                    'first_name': fn,
                    'last_name': ln,
                    'email': email,
                    'phone': f'+91 98100 100{idx:02d}',
                    'gender': gender,
                    'department': dept,
                    'semester': sem,
                    'admission_date': today - timedelta(days=30 * (idx + 1)),
                    'status': status,
                },
            )
            created_students.append(student)

        rng = random.Random(42)
        statuses = ['Present', 'Present', 'Present', 'Present', 'Late', 'Absent']
        att_count = 0
        for day_offset in range(7):
            att_date = today - timedelta(days=day_offset)
            for s in created_students:
                if s.status != 'Active':
                    continue
                _, was_created = Attendance.objects.get_or_create(
                    student=s,
                    date=att_date,
                    defaults={'status': rng.choice(statuses)},
                )
                if was_created:
                    att_count += 1

        subjects_by_dept = {
            'Computer Science': ['Data Structures', 'Operating Systems', 'Database Systems'],
            'Information Technology': ['Computer Networks', 'Web Engineering', 'Cloud Computing'],
            'Electronics & Comm.': ['Digital Logic', 'Signal Processing', 'Microcontrollers'],
            'Mechanical Engineering': ['Thermodynamics', 'Fluid Mechanics', 'Machine Design'],
            'Civil Engineering': ['Structural Analysis', 'Surveying', 'Geotechnical Eng.'],
            'Business Administration': ['Financial Accounting', 'Marketing Management', 'Business Analytics'],
        }

        marks_count = 0
        for s in created_students:
            for subj in subjects_by_dept.get(s.department, ['Core Subject']):
                if not ExamMark.objects.filter(student=s, exam_name='Mid-Term 2026', subject=subj).exists():
                    score = Decimal(str(rng.randint(52, 98)))
                    ExamMark.objects.create(
                        student=s,
                        exam_name='Mid-Term 2026',
                        subject=subj,
                        marks_obtained=score,
                        max_marks=Decimal('100'),
                        exam_date=today - timedelta(days=10),
                    )
                    marks_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seed complete: {len(created_students)} students, {att_count} new attendance logs, {marks_count} new exam marks.'
            )
        )
