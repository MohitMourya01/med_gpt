from rest_framework import serializers
from .models import Conversation, ConversationMessage, Medicine, Order, OrderItem


class ConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ('conversation_id', 'created_at', 'updated_at')


class ConversationMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConversationMessage
        fields = ('message', 'message_type', 'created_at')


class NewChatSerializer(serializers.Serializer):
    pass  # No fields needed for new chat creation


class SendMessageSerializer(serializers.Serializer):
    message = serializers.CharField()
    conversation_id = serializers.CharField()


class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = (
            'id', 'name', 'generic_name', 'description', 'price_per_unit',
            'available_quantity', 'unit', 'category', 'manufacturer',
            'prescription_required', 'is_active'
        )


class OrderItemSerializer(serializers.ModelSerializer):
    medicine = MedicineSerializer(read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ('medicine', 'quantity', 'unit_price', 'total_price')


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    short_order_id = serializers.ReadOnlyField()
    
    class Meta:
        model = Order
        fields = (
            'order_id', 'short_order_id', 'status', 'total_amount',
            'delivery_address', 'notes', 'created_at', 'updated_at',
            'estimated_delivery', 'items'
        )
