from django.urls import path
from . import views

urlpatterns = [
    path('new-chat/', views.new_chat, name='new_chat'),
    path('send-message/', views.send_message, name='send_message'),
    path('medical-chat/', views.medical_chat, name='medical_chat'),
    path('conversations/', views.get_user_conversations, name='get_user_conversations'),
    path('conversations/<str:conversation_id>/messages/', views.get_conversation_messages, name='get_conversation_messages'),
    
    # Medicine endpoints
    path('medicines/search/', views.search_medicines, name='search_medicines'),
    path('medicines/search/advanced/', views.search_medicines_advanced, name='search_medicines_advanced'),
    path('medicines/<int:medicine_id>/stock/', views.get_medicine_stock, name='get_medicine_stock'),
    path('medicines/categories/', views.get_medicine_categories, name='get_medicine_categories'),
    path('medicines/manufacturers/', views.get_medicine_manufacturers, name='get_medicine_manufacturers'),
    path('medicines/low-stock/', views.get_low_stock_medicines, name='get_low_stock_medicines'),
    path('medicines/out-of-stock/', views.get_out_of_stock_medicines, name='get_out_of_stock_medicines'),
    
    # Order endpoints
    path('orders/', views.get_user_orders, name='get_user_orders'),
    path('orders/<str:order_id>/', views.get_order_details, name='get_order_details'),
]
