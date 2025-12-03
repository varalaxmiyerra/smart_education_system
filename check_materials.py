import os
import sys
import django
from django.conf import settings

# Add the project directory to the Python path
sys.path.append('c:\\Users\\LENOVO\\Desktop\\smart educaationsystem')

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_education_system.settings')

# Setup Django
django.setup()

from admin_panel.models import Material

def check_materials():
    print("Checking materials in database...")
    print(f"Total materials: {Material.objects.count()}")
    
    materials = Material.objects.all()
    for material in materials:
        print(f"Title: {material.title}")
        print(f"File name: {material.file.name}")
        print(f"File URL: {material.file.url}")
        print(f"File path: {material.file.path}")
        print(f"Approved: {material.approved}")
        print("-" * 40)

if __name__ == "__main__":
    check_materials()