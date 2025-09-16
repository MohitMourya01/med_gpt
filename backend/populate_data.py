#!/usr/bin/env python
import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_chatbot.settings')
django.setup()

from chat.models import Medicine

def create_sample_medicines():
    """Create sample medicine data"""
    medicines_data = [
        {
            'name': 'Paracetamol',
            'generic_name': 'Acetaminophen',
            'description': 'Pain reliever and fever reducer',
            'price_per_unit': 2.50,
            'available_quantity': 100,
            'unit': 'tablets',
            'category': 'Analgesic',
            'manufacturer': 'Generic Pharma',
            'prescription_required': False,
            'is_active': True
        },
        {
            'name': 'Ibuprofen',
            'generic_name': 'Ibuprofen',
            'description': 'Anti-inflammatory pain reliever',
            'price_per_unit': 3.75,
            'available_quantity': 75,
            'unit': 'tablets',
            'category': 'NSAID',
            'manufacturer': 'MediCorp',
            'prescription_required': False,
            'is_active': True
        },
        {
            'name': 'Amoxicillin',
            'generic_name': 'Amoxicillin',
            'description': 'Antibiotic for bacterial infections',
            'price_per_unit': 15.00,
            'available_quantity': 50,
            'unit': 'capsules',
            'category': 'Antibiotic',
            'manufacturer': 'Antibio Labs',
            'prescription_required': True,
            'is_active': True
        },
        {
            'name': 'Aspirin',
            'generic_name': 'Acetylsalicylic Acid',
            'description': 'Pain reliever and blood thinner',
            'price_per_unit': 1.25,
            'available_quantity': 200,
            'unit': 'tablets',
            'category': 'Analgesic',
            'manufacturer': 'Heart Health Inc',
            'prescription_required': False,
            'is_active': True
        },
        {
            'name': 'Omeprazole',
            'generic_name': 'Omeprazole',
            'description': 'Proton pump inhibitor for acid reflux',
            'price_per_unit': 8.50,
            'available_quantity': 30,
            'unit': 'capsules',
            'category': 'PPI',
            'manufacturer': 'Digestive Care',
            'prescription_required': True,
            'is_active': True
        }
    ]
    
    for medicine_data in medicines_data:
        medicine, created = Medicine.objects.get_or_create(
            name=medicine_data['name'],
            defaults=medicine_data
        )
        if created:
            print(f"Created: {medicine.name}")
        else:
            print(f"Already exists: {medicine.name}")

if __name__ == "__main__":
    create_sample_medicines()
    print("Sample medicines created successfully!")
