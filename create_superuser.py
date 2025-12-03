import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_education_system.settings')
django.setup()

# Create superuser
from django.contrib.auth.models import User

# Check if superuser already exists
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Superuser 'admin' created successfully with password 'admin123'")
else:
    print("Superuser 'admin' already exists")