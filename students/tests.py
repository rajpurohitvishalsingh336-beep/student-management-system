from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Attendance, ExamMark, Student


class StudentManagementTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username='admin_test',
            email='admin@college.edu',
            password='StrongPassword123!',
        )
        self.student_male = Student.objects.create(
            student_id='STU2026101',
            roll_number='CS26-101',
            first_name='Arjun',
            last_name='Rao',
            email='arjun.rao@college.edu',
            gender='Male',
            department='Computer Science',
            semester=3,
            status='Active',
        )
        self.student_female = Student.objects.create(
            student_id='STU2026102',
            roll_number='IT26-102',
            first_name='Kavya',
            last_name='Menon',
            email='kavya.menon@college.edu',
            gender='Female',
            department='Information Technology',
            semester=5,
            status='Active',
        )

    def test_auth_required_for_dashboard_and_login_flow(self):
        resp = self.client.get(reverse('dashboard'))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('dashboard')}")

        logged_in = self.client.login(username='admin_test', password='StrongPassword123!')
        self.assertTrue(logged_in)

        dash_resp = self.client.get(reverse('dashboard'))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, 'Arjun Rao')
        self.assertEqual(dash_resp.context['total_students'], 2)
        self.assertEqual(dash_resp.context['male_students'], 1)
        self.assertEqual(dash_resp.context['female_students'], 1)

    def test_student_crud_and_search_filter(self):
        self.client.login(username='admin_test', password='StrongPassword123!')

        # Create
        create_resp = self.client.post(
            reverse('student_create'),
            {
                'student_id': 'STU2026103',
                'roll_number': 'EC26-103',
                'first_name': 'Neha',
                'last_name': 'Singh',
                'email': 'neha.singh@college.edu',
                'gender': 'Female',
                'department': 'Electronics & Comm.',
                'semester': 2,
                'admission_date': date.today().isoformat(),
                'status': 'Active',
            },
        )
        created = Student.objects.get(student_id='STU2026103')
        self.assertRedirects(create_resp, reverse('student_detail', args=[created.pk]))

        # Search and filter
        search_resp = self.client.get(reverse('student_list'), {'q': 'EC26-103', 'gender': 'Female'})
        self.assertEqual(search_resp.status_code, 200)
        self.assertContains(search_resp, 'Neha Singh')
        self.assertNotContains(search_resp, 'Arjun Rao')

        # Update
        update_resp = self.client.post(
            reverse('student_update', args=[created.pk]),
            {
                'student_id': 'STU2026103',
                'roll_number': 'EC26-103',
                'first_name': 'Neha',
                'last_name': 'Sharma',
                'email': 'neha.singh@college.edu',
                'gender': 'Female',
                'department': 'Electronics & Comm.',
                'semester': 4,
                'admission_date': date.today().isoformat(),
                'status': 'Active',
            },
        )
        self.assertRedirects(update_resp, reverse('student_detail', args=[created.pk]))
        created.refresh_from_db()
        self.assertEqual(created.last_name, 'Sharma')
        self.assertEqual(created.semester, 4)

        # Delete
        del_resp = self.client.post(reverse('student_delete', args=[created.pk]))
        self.assertRedirects(del_resp, reverse('student_list'))
        self.assertFalse(Student.objects.filter(pk=created.pk).exists())

    def test_automatic_percentage_and_grade_calculation(self):
        mark = ExamMark.objects.create(
            student=self.student_male,
            exam_name='Mid-Term',
            subject='Algorithms',
            marks_obtained=Decimal('43'),
            max_marks=Decimal('50'),
        )
        self.assertEqual(mark.percentage, Decimal('86.00'))
        self.assertEqual(mark.grade, 'A')

        invalid_mark = ExamMark(
            student=self.student_male,
            exam_name='Mid-Term',
            subject='Algorithms',
            marks_obtained=Decimal('60'),
            max_marks=Decimal('50'),
        )
        with self.assertRaises(ValidationError):
            invalid_mark.full_clean()

    def test_bulk_attendance_and_dashboard_stats(self):
        self.client.login(username='admin_test', password='StrongPassword123!')
        today_str = date.today().isoformat()

        resp = self.client.post(
            reverse('attendance_list'),
            {
                'action': 'bulk_mark',
                'mark_date': today_str,
                f'status_{self.student_male.id}': 'Present',
                f'remarks_{self.student_male.id}': 'On time',
                f'status_{self.student_female.id}': 'Absent',
                f'remarks_{self.student_female.id}': 'Leave',
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Attendance.objects.filter(date=date.today()).count(), 2)

        dash = self.client.get(reverse('dashboard'))
        self.assertEqual(dash.context['attendance_percentage'], 50.0)

    def test_csv_exports(self):
        self.client.login(username='admin_test', password='StrongPassword123!')
        ExamMark.objects.create(
            student=self.student_male,
            exam_name='Final',
            subject='DBMS',
            marks_obtained=Decimal('90'),
            max_marks=Decimal('100'),
        )
        Attendance.objects.create(student=self.student_male, date=date.today(), status='Present')

        for url_name, expected_text in [
            ('export_students_csv', 'STU2026101'),
            ('export_attendance_csv', 'Present'),
            ('export_marks_csv', '90.00%'),
        ]:
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp['Content-Type'], 'text/csv')
            self.assertIn(expected_text, resp.content.decode('utf-8'))

        profile_csv = self.client.get(reverse('export_student_profile_csv', args=[self.student_male.pk]))
        self.assertEqual(profile_csv.status_code, 200)
        self.assertIn('DBMS', profile_csv.content.decode('utf-8'))
