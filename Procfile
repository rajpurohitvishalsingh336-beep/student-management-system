web: python manage.py collectstatic --no-input && python manage.py migrate && python manage.py seed_data --create-admin && gunicorn sms_project.wsgi:application --bind 0.0.0.0:$PORT
