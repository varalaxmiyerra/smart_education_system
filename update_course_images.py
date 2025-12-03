import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_education_system.settings')
django.setup()

from admin_panel.models import Course

def update_course_images():
    # Get all courses
    courses = Course.objects.all()
    
    # Sample image URLs for different course categories
    image_urls = {
        'Python': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/python-course.jpg',
        'Web': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/web-development-course.jpg',
        'Data': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/data-science-course.jpg',
        'JavaScript': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/javascript-course.jpg',
        'AI': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/ai-course.jpg',
        'Machine': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/machine-learning-course.jpg',
        'Mobile': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/mobile-app-course.jpg',
        'Database': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/database-course.jpg',
        'Cloud': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/cloud-computing-course.jpg',
        'Security': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/cybersecurity-course.jpg',
    }
    
    print("Updating courses with image URLs...")
    
    for course in courses:
        # Assign image URL based on course name
        image_assigned = False
        for keyword, url in image_urls.items():
            if keyword.lower() in course.name.lower():
                course.image_url = url
                course.save()
                print(f"Updated {course.name} with image URL")
                image_assigned = True
                break
        
        # If no specific image found, assign a default one
        if not image_assigned:
            course.image_url = 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1731438000/default-course.jpg'
            course.save()
            print(f"Updated {course.name} with default image URL")
    
    print("Course image URLs updated successfully!")

if __name__ == '__main__':
    update_course_images()