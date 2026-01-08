"""
ASGI config for keke_food project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'keke_food.settings')

application = get_asgi_application()
