from django.urls import path

from . import views

urlpatterns = [
    # Authentication
    path('login/', views.AdminLoginView.as_view(), name='login'),
    path('logout/', views.admin_logout, name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Students
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_create, name='student_create'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    path('students/<int:pk>/edit/', views.student_update, name='student_update'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    path('students/<int:pk>/export/', views.export_student_profile_csv, name='export_student_profile_csv'),

    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/<int:pk>/delete/', views.attendance_delete, name='attendance_delete'),

    # Examination Marks
    path('marks/', views.marks_list, name='marks_list'),
    path('marks/add/', views.mark_create, name='mark_create'),
    path('marks/<int:pk>/edit/', views.mark_update, name='mark_update'),
    path('marks/<int:pk>/delete/', views.mark_delete, name='mark_delete'),

    # Reports & CSV Exports
    path('reports/', views.reports_dashboard, name='reports_dashboard'),
    path('reports/export/students/', views.export_students_csv, name='export_students_csv'),
    path('reports/export/attendance/', views.export_attendance_csv, name='export_attendance_csv'),
    path('reports/export/marks/', views.export_marks_csv, name='export_marks_csv'),
]
