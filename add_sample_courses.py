#!/usr/bin/env python
"""
Script to add sample courses to the Smart Education System
"""

import os
import sys
import django

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_education_system.settings')
django.setup()

from admin_panel.models import Course, Trainer

def add_sample_courses():
    """Add sample courses to the database"""
    
    # First, check if we have trainers
    trainers = Trainer.objects.all()
    if not trainers.exists():
        print("No trainers found. Please add trainers first.")
        return
    
    # Get the first trainer as default
    default_trainer = trainers.first()
    
    # Sample courses data
    sample_courses = [
        {
            'name': 'Introduction to Python Programming',
            'description': 'Learn the basics of Python programming language, including variables, loops, functions, and object-oriented programming concepts.',
            'trainer': default_trainer,
            'image_url': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1757678139/1020ec0d-9745-433f-a1c4-2aaf3b0a4141_jh3vco.jpg'
        },
        {
            'name': 'Web Development Fundamentals',
            'description': 'Master the fundamentals of web development including HTML, CSS, and JavaScript to build interactive websites.',
            'trainer': default_trainer,
            'image_url': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1757678680/Website_Development_Company_in_UAE_jsm83s.jpg'
        },
        {
            'name': 'Data Science with Python',
            'description': 'Explore data analysis, visualization, and machine learning techniques using Python libraries like Pandas, NumPy, and Scikit-learn.',
            'trainer': default_trainer,
            'image_url': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1763444933/Python_Web_Scraping_Expert___Data_Extraction_Automation_bdq8k1.jpg'
        },
        {
            'name': 'Advanced JavaScript',
            'description': 'Deep dive into advanced JavaScript concepts including closures, prototypes, async programming, and modern ES6+ features.',
            'trainer': default_trainer,
            'image_url': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1759753153/39_of_the_best_JavaScript_libraries_and_frameworks_to_try_in_2021_-_Layout___Creative_content_for____rupsjb.jpg'
        },
        {
            'name': 'Artificial Intelligence Basics',
            'description': 'Introduction to AI concepts, machine learning algorithms, neural networks, and practical applications in various industries.',
            'trainer': default_trainer,
            'image_url': 'https://res.cloudinary.com/ds3wuvkwo/image/upload/v1763444933/Artificial_Intelligence_AI_is_revolutionizing_y0dsst.jpg'
        }
    ]
    
    # Add courses to database
    courses_added = 0
    for course_data in sample_courses:
        # Check if course already exists
        if not Course.objects.filter(name=course_data['name']).exists():
            Course.objects.create(**course_data)
            courses_added += 1
            print(f"Added course: {course_data['name']}")
        else:
            print(f"Course already exists: {course_data['name']}")
    
    print(f"\nSuccessfully added {courses_added} new courses!")
    print(f"Total courses in database: {Course.objects.count()}")

if __name__ == '__main__':
    add_sample_courses()