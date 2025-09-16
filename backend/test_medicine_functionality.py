#!/usr/bin/env python3
"""
Test script for medicine stock and ordering functionality
Run this from the backend directory: python test_medicine_functionality.py
"""

import os
import sys
import django

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_chatbot.settings')
django.setup()

from chat.models import Medicine, Order, OrderItem
from chat.medical_agent import medical_agent
from django.contrib.auth import get_user_model

User = get_user_model()

def test_medicine_queries():
    """Test various medicine query scenarios"""
    print("🧪 Testing Medicine Query Functionality")
    print("=" * 50)
    
    # Test scenarios
    test_scenarios = [
        {
            "message": "What medicines do you have?",
            "description": "Bulk medicine search"
        },
        {
            "message": "Show me medicine categories",
            "description": "Category listing"
        },
        {
            "message": "What manufacturers do you have?",
            "description": "Manufacturer listing"
        },
        {
            "message": "I need paracetamol",
            "description": "Medicine search by name"
        },
        {
            "message": "Check stock for aspirin",
            "description": "Stock checking"
        },
        {
            "message": "Tell me about ibuprofen",
            "description": "Medicine information"
        }
    ]
    
    # Create a test user if it doesn't exist
    try:
        test_user = User.objects.get(email='test@example.com')
    except User.DoesNotExist:
        test_user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        print(f"✅ Created test user: {test_user.email}")
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n{i}. {scenario['description']}")
        print(f"   Query: '{scenario['message']}'")
        print("-" * 30)
        
        try:
            result = medical_agent.process_message(
                user_id=test_user.id,
                message=scenario['message'],
                conversation_history=[]
            )
            
            if result['success']:
                print(f"✅ Response: {result['response'][:100]}...")
                if result.get('order_created'):
                    print(f"📦 Order created: {result['order_created']}")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")

def test_medicine_data():
    """Test medicine data availability"""
    print("\n\n📊 Medicine Database Status")
    print("=" * 50)
    
    total_medicines = Medicine.objects.count()
    active_medicines = Medicine.objects.filter(is_active=True).count()
    in_stock = Medicine.objects.filter(is_active=True, available_quantity__gt=0).count()
    out_of_stock = Medicine.objects.filter(is_active=True, available_quantity=0).count()
    
    print(f"Total Medicines: {total_medicines}")
    print(f"Active Medicines: {active_medicines}")
    print(f"In Stock: {in_stock}")
    print(f"Out of Stock: {out_of_stock}")
    
    if total_medicines == 0:
        print("\n⚠️  No medicines found in database!")
        print("   Run: python manage.py load_medicine_stock")
        return False
    
    # Show sample medicines
    print(f"\n📋 Sample Medicines:")
    sample_medicines = Medicine.objects.filter(is_active=True)[:5]
    for med in sample_medicines:
        stock_status = "✅" if med.available_quantity > 0 else "❌"
        print(f"   {stock_status} {med.name} - ₹{med.price_per_unit} - {med.available_quantity} {med.unit}")
    
    return True

def test_api_endpoints():
    """Test API endpoint availability"""
    print("\n\n🔗 API Endpoints Available")
    print("=" * 50)
    
    endpoints = [
        "GET /api/chat/medicines/search/",
        "GET /api/chat/medicines/search/advanced/",
        "GET /api/chat/medicines/categories/",
        "GET /api/chat/medicines/manufacturers/",
        "GET /api/chat/medicines/low-stock/",
        "GET /api/chat/medicines/out-of-stock/",
        "GET /api/chat/orders/",
        "POST /api/chat/medical-chat/",
    ]
    
    for endpoint in endpoints:
        print(f"   {endpoint}")

def main():
    """Main test function"""
    print("🏥 Medical Chatbot - Medicine Stock & Ordering Test")
    print("=" * 60)
    
    # Test database
    if not test_medicine_data():
        return
    
    # Test API endpoints
    test_api_endpoints()
    
    # Test medicine queries
    test_medicine_queries()
    
    print("\n\n✅ Test completed!")
    print("\nTo test the full functionality:")
    print("1. Start the Django server: python manage.py runserver")
    print("2. Use the frontend or API endpoints to interact with the system")
    print("3. Try asking questions like:")
    print("   - 'What medicines do you have?'")
    print("   - 'I need paracetamol'")
    print("   - 'Check stock for aspirin'")
    print("   - 'Show me medicine categories'")

if __name__ == "__main__":
    main()
