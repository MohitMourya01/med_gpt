import uuid
from django.db import models
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Conversation, ConversationMessage, Medicine, Order
from .serializers import ConversationSerializer, ConversationMessageSerializer, NewChatSerializer, SendMessageSerializer, MedicineSerializer, OrderSerializer
from .ai_core import llm
from .medical_agent import medical_agent


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def new_chat(request):
    serializer = NewChatSerializer(data=request.data)
    if serializer.is_valid():
        conversation_id = str(uuid.uuid4())
        conversation = Conversation.objects.create(
            user=request.user,
            conversation_id=conversation_id
        )
        return Response({
            'message': 'New chat created successfully',
            'conversation': ConversationSerializer(conversation).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message(request):
    serializer = SendMessageSerializer(data=request.data)
    if serializer.is_valid():
        message = serializer.validated_data['message']
        conversation_id = serializer.validated_data['conversation_id']
        
        try:
            conversation = Conversation.objects.get(
                conversation_id=conversation_id,
                user=request.user
            )
        except Conversation.DoesNotExist:     
            return Response({
                'error': 'Conversation not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Save user message
        user_message = ConversationMessage.objects.create(
            conversation=conversation,
            message=message,
            message_type='user'
        )
        
        # Get AI response
        try:
            ai_response = llm.invoke(message)
            ai_message = ai_response.content
        except Exception as e:
            ai_message = "I'm sorry, I'm having trouble processing your request right now. Please try again later."
        
        # Save AI message
        ai_message_obj = ConversationMessage.objects.create(
            conversation=conversation,
            message=ai_message,
            message_type='ai'
        )
        
        return Response({
            'message': 'Message sent successfully',
            'user_message': ConversationMessageSerializer(user_message).data,
            'ai_response': ConversationMessageSerializer(ai_message_obj).data
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_conversation_messages(request, conversation_id):
    try:
        conversation = Conversation.objects.get(
            conversation_id=conversation_id,
            user=request.user
        )
        messages = ConversationMessage.objects.filter(conversation=conversation).order_by('created_at')
        serializer = ConversationMessageSerializer(messages, many=True)
        return Response({
            'messages': serializer.data
        }, status=status.HTTP_200_OK)
    except Conversation.DoesNotExist:
        return Response({
            'error': 'Conversation not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_conversations(request):
    conversations = Conversation.objects.filter(user=request.user).order_by('-created_at')
    serializer = ConversationSerializer(conversations, many=True)
    return Response({
        'conversations': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def medical_chat(request):
    """Handle medical agent conversations with order processing"""
    serializer = SendMessageSerializer(data=request.data)
    if serializer.is_valid():
        message = serializer.validated_data['message']
        conversation_id = serializer.validated_data['conversation_id']
        
        try:
            conversation = Conversation.objects.get(
                conversation_id=conversation_id,
                user=request.user
            )
        except Conversation.DoesNotExist:
            return Response({
                'error': 'Conversation not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get conversation history
        conversation_messages = ConversationMessage.objects.filter(
            conversation=conversation
        ).order_by('created_at')
        
        # Convert to the format expected by medical agent
        conversation_history = []
        for msg in conversation_messages:
            conversation_history.append({
                "role": msg.message_type,
                "content": msg.message
            })
        
        # Add the new user message to conversation history
        conversation_history.append({
            "role": "user",
            "content": message
        })
        
        # Process with medical agent
        result = medical_agent.process_message(
            user_id=request.user.id,
            message=message,
            conversation_history=conversation_history
        )
        
        if result['success']:
            # Save user message
            user_message = ConversationMessage.objects.create(
                conversation=conversation,
                message=message,
                message_type='user'
            )
            
            # Save AI response
            ai_message = ConversationMessage.objects.create(
                conversation=conversation,
                message=result['response'],
                message_type='ai'
            )
            
            response_data = {
                'message': 'Message processed successfully',
                'user_message': ConversationMessageSerializer(user_message).data,
                'ai_response': ConversationMessageSerializer(ai_message).data,
                'conversation_history': result['conversation_history']
            }
            
            # Add order info if order was created
            if result.get('order_created'):
                response_data['order_created'] = True
                response_data['order_id'] = result['order_created']
            
            return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Failed to process message',
                'details': result.get('error', 'Unknown error')
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_medicines(request):
    """Search for medicines by name"""
    query = request.GET.get('q', '')
    if not query:
        return Response({
            'medicines': []
        }, status=status.HTTP_200_OK)
    
    medicines = Medicine.objects.filter(
        name__icontains=query,
        is_active=True
    )[:10]  # Limit to 10 results
    
    serializer = MedicineSerializer(medicines, many=True)
    return Response({
        'medicines': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_orders(request):
    """Get user's order history"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    serializer = OrderSerializer(orders, many=True)
    return Response({
        'orders': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_order_details(request, order_id):
    """Get detailed information about a specific order"""
    try:
        order = Order.objects.get(order_id=order_id, user=request.user)
        serializer = OrderSerializer(order)
        return Response({
            'order': serializer.data
        }, status=status.HTTP_200_OK)
    except Order.DoesNotExist:
        return Response({
            'error': 'Order not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_medicine_stock(request, medicine_id):
    """Get stock information for a specific medicine"""
    try:
        medicine = Medicine.objects.get(id=medicine_id, is_active=True)
        return Response({
            'medicine': {
                'id': medicine.id,
                'name': medicine.name,
                'generic_name': medicine.generic_name,
                'available_quantity': medicine.available_quantity,
                'unit': medicine.unit,
                'price_per_unit': float(medicine.price_per_unit),
                'is_available': medicine.is_available,
                'manufacturer': medicine.manufacturer,
                'category': medicine.category,
                'prescription_required': medicine.prescription_required
            }
        }, status=status.HTTP_200_OK)
    except Medicine.DoesNotExist:
        return Response({
            'error': 'Medicine not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_medicines_advanced(request):
    """Advanced medicine search with filters"""
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    manufacturer = request.GET.get('manufacturer', '')
    in_stock_only = request.GET.get('in_stock_only', 'false').lower() == 'true'
    prescription_required = request.GET.get('prescription_required', '')
    
    medicines = Medicine.objects.filter(is_active=True)
    
    if query:
        medicines = medicines.filter(
            models.Q(name__icontains=query) | 
            models.Q(generic_name__icontains=query)
        )
    
    if category:
        medicines = medicines.filter(category__icontains=category)
    
    if manufacturer:
        medicines = medicines.filter(manufacturer__icontains=manufacturer)
    
    if in_stock_only:
        medicines = medicines.filter(available_quantity__gt=0)
    
    if prescription_required:
        medicines = medicines.filter(prescription_required=prescription_required == 'true')
    
    medicines = medicines[:20]  # Limit to 20 results
    serializer = MedicineSerializer(medicines, many=True)
    
    return Response({
        'medicines': serializer.data,
        'total_count': medicines.count()
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_medicine_categories(request):
    """Get all available medicine categories"""
    categories = Medicine.objects.filter(
        is_active=True,
        category__isnull=False
    ).values_list('category', flat=True).distinct().order_by('category')
    
    return Response({
        'categories': list(categories)
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_medicine_manufacturers(request):
    """Get all available medicine manufacturers"""
    manufacturers = Medicine.objects.filter(
        is_active=True,
        manufacturer__isnull=False
    ).values_list('manufacturer', flat=True).distinct().order_by('manufacturer')
    
    return Response({
        'manufacturers': list(manufacturers)
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_low_stock_medicines(request):
    """Get medicines with low stock (less than 10 units)"""
    threshold = request.GET.get('threshold', 10)
    try:
        threshold = int(threshold)
    except ValueError:
        threshold = 10
    
    medicines = Medicine.objects.filter(
        is_active=True,
        available_quantity__lte=threshold,
        available_quantity__gt=0
    ).order_by('available_quantity')
    
    serializer = MedicineSerializer(medicines, many=True)
    return Response({
        'medicines': serializer.data,
        'threshold': threshold
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_out_of_stock_medicines(request):
    """Get medicines that are out of stock"""
    medicines = Medicine.objects.filter(
        is_active=True,
        available_quantity=0
    ).order_by('name')
    
    serializer = MedicineSerializer(medicines, many=True)
    return Response({
        'medicines': serializer.data
    }, status=status.HTTP_200_OK)