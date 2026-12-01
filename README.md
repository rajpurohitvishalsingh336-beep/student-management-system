# EduPulse — College Student Management System (Django)

A full-stack **College Student Management System** built with **Python, Django, SQLite, HTML5, CSS3, JavaScript, Bootstrap 5, and Chart.js**.

## Features

- **Admin Authentication**: Login/logout protection across all administration routes plus Django Admin (`/admin/`).
- **Student Registration & Management**: Add, update, view, and delete students with unique **Student ID** and **Roll Number**, department, semester, gender, guardian info, and status.
- **Student Profile Page**: Dedicated profile view showing personal/academic details, attendance history, exam marks, automatic overall percentage & grade, individual charts, quick-add modals, and individual CSV export.
- **Attendance Management & Analytics**: Bulk daily attendance marking by date/department/semester, single-record updates, filterable history log, and Chart.js attendance trend/department/status charts.
- **Examination Marks & Automatic Percentage Calculation**: Record marks with server-side validation (`marks_obtained <= max_marks`), real-time JavaScript preview, and automatic database persistence of `percentage` and `grade`.
- **Search & Filtering**: Filter students by ID, roll number, name, email, department, semester, gender, and status.
- **Administration Dashboard**: Live SQLite-backed KPIs (Total Students, Recorded Male/Female Counts, Average Marks %, Attendance %, Recent Registrations) and interactive Chart.js visualizations.
- **CSV Reports**: Export filtered student summaries, attendance logs, examination marks, and individual student reports as CSV files.

## Folder Structure

```text
student-management-system/
├── manage.py
├── requirements.txt
├── README.md
├── sms_project/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── students/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   └── management/commands/seed_data.py
├── static/
│   ├── css/style.css
│   └── js/
│       ├── main.js
│       └── charts.js
└── templates/
    ├── base.html
    └── students/
        ├── attendance_list.html
        ├── dashboard.html
        ├── login.html
        ├── mark_form.html
        ├── marks_list.html
        ├── reports.html
        ├── student_confirm_delete.html
        ├── student_detail.html
        ├── student_form.html
        └── student_list.html
```

## Windows Installation & Execution

Open PowerShell in the project folder:

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run database migrations
python manage.py migrate

# 4. Create an administrator account (or use seed_data --create-admin)
python manage.py createsuperuser

# Optional: Seed sample students, attendance, and marks (+ default admin: admin / Admin@123)
python manage.py seed_data --create-admin

# 5. Start the development server
python manage.py runserver
```

Open your browser at **http://127.0.0.1:8000/** and sign in.

## Running Tests

```powershell
.\.venv\Scripts\python.exe manage.py test
```
