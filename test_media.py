import requests
import time

# Wait a moment for the server to fully start
time.sleep(2)

try:
    # Test if we can access a media file
    response = requests.head('http://127.0.0.1:8000/media/materials/Web_Development_Guide.docx')
    print(f"Status code: {response.status_code}")
    print(f"Headers: {response.headers}")
    
    if response.status_code == 200:
        print("Media file is accessible!")
    else:
        print("Media file is not accessible")
        
except Exception as e:
    print(f"Error accessing media file: {e}")