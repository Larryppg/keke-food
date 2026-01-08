web: python manage.py migrate && python manage.py collectstatic --noinput && gunicorn keke_food.wsgi:application --bind 0.0.0.0:$PORT
