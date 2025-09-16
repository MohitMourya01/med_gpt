import re
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from .models import Medicine, Order, OrderItem
from .ai_core import llm


class SimpleMedicalAgent:
    def __init__(self):
        pass
    
    def process_message(self, user_id: int, message: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """Process a user message and return the response"""
        if conversation_history is None:
            conversation_history = []
        
        try:
            # Analyze the message
            analysis = self._analyze_message(message)
            
            # Route based on analysis
            if analysis["intent"] in ["order", "purchase", "buy"] and analysis["medicine_name"]:
                return self._handle_medicine_request(user_id, message, analysis, conversation_history)
            elif analysis["intent"] == "confirm_order":
                return self._handle_order_confirmation(user_id, message, analysis, conversation_history)
            else:
                return self._handle_general_chat(message, conversation_history)
                
        except Exception as e:
            print(f"Error in medical agent: {e}")
            return {
                "success": False,
                "response": "I apologize, but I encountered an error. Please try again.",
                "conversation_history": conversation_history,
                "error": str(e)
            }
    
    def _analyze_message(self, message: str) -> Dict[str, Any]:
        """Analyze user message to determine intent and extract information"""
        analysis_prompt = f"""
        Analyze this user message and extract information about medicine ordering:
        
        User message: "{message}"
        
        Extract:
        1. Medicine name (if mentioned)
        2. Quantity requested (if mentioned)
        3. Intent: "order", "purchase", "buy", "check_availability", "general_info", or "other"
        4. Confirmation intent: "yes", "no", "confirm", "book", "place_order" (if confirming an order)
        
        Respond in JSON format:
        {{
            "medicine_name": "extracted medicine name or null",
            "quantity": extracted_quantity_or_null,
            "intent": "order/purchase/buy/check_availability/general_info/other",
            "confirmation": "yes/no/confirm/book/place_order or null",
            "needs_quantity": true_if_quantity_needed_but_not_provided
        }}
        """
        
        try:
            response = llm.invoke(analysis_prompt)
            analysis = json.loads(response.content)
            return analysis
        except Exception as e:
            print(f"Error in analysis: {e}")
            return {
                "medicine_name": None,
                "quantity": None,
                "intent": "general_info",
                "confirmation": None,
                "needs_quantity": False
            }
    
    def _handle_medicine_request(self, user_id: int, message: str, analysis: Dict, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Handle medicine purchase requests"""
        try:
            medicine_name = analysis["medicine_name"]
            requested_qty = analysis["quantity"] or 1
            
            # Search for medicine
            medicines = Medicine.objects.filter(
                name__icontains=medicine_name,
                is_active=True
            )
            
            if not medicines.exists():
                medicines = Medicine.objects.filter(
                    generic_name__icontains=medicine_name,
                    is_active=True
                )
            
            if medicines.exists():
                medicine = medicines.first()
                
                if medicine.available_quantity >= requested_qty:
                    # Medicine is available
                    total_cost = medicine.price_per_unit * requested_qty
                    
                    response = f"""
                    ✅ Great news! {medicine.name} is available in our inventory.
                    
                    📋 Order Details:
                    • Medicine: {medicine.name}
                    • Quantity: {requested_qty} {medicine.unit}
                    • Price per {medicine.unit}: ₹{medicine.price_per_unit}
                    • Total Cost: ₹{total_cost}
                    
                    💊 Additional Information:
                    • Generic Name: {medicine.generic_name or 'N/A'}
                    • Manufacturer: {medicine.manufacturer or 'N/A'}
                    • Category: {medicine.category or 'N/A'}
                    • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}
                    
                    Would you like to place this order? Please confirm by saying 'Yes' or 'Book this order'.
                    """
                    
                    # Store medicine info in conversation for later confirmation
                    conversation_history.append({
                        "role": "user",
                        "content": message
                    })
                    conversation_history.append({
                        "role": "assistant", 
                        "content": response
                    })
                    
                    return {
                        "success": True,
                        "response": response,
                        "conversation_history": conversation_history,
                        "medicine_info": {
                            "id": medicine.id,
                            "name": medicine.name,
                            "quantity": requested_qty,
                            "price": float(medicine.price_per_unit),
                            "total_cost": float(total_cost)
                        }
                    }
                else:
                    response = f"""
                    ⚠️ {medicine.name} is available but we only have {medicine.available_quantity} {medicine.unit} in stock.
                    
                    You requested {requested_qty} {medicine.unit}, but we can only provide {medicine.available_quantity} {medicine.unit}.
                    
                    Would you like to:
                    1. Order the available quantity ({medicine.available_quantity} {medicine.unit})
                    2. Wait for restocking
                    3. Look for alternatives
                    
                    Please let me know your preference.
                    """
                    
                    conversation_history.append({
                        "role": "user",
                        "content": message
                    })
                    conversation_history.append({
                        "role": "assistant",
                        "content": response
                    })
                    
                    return {
                        "success": True,
                        "response": response,
                        "conversation_history": conversation_history
                    }
            else:
                response = f"""
                ❌ Sorry, we don't have '{medicine_name}' in our current inventory.
                
                Here are some suggestions:
                • Please check the spelling of the medicine name
                • Try searching with the generic name
                • Ask me about similar medicines in the same category
                
                Would you like me to help you find alternatives or check for similar medicines?
                """
                
                conversation_history.append({
                    "role": "user",
                    "content": message
                })
                conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                
                return {
                    "success": True,
                    "response": response,
                    "conversation_history": conversation_history
                }
                
        except Exception as e:
            error_response = f"I apologize, but I encountered an error while checking the medicine availability. Please try again or contact support."
            conversation_history.append({
                "role": "user",
                "content": message
            })
            conversation_history.append({
                "role": "assistant",
                "content": error_response
            })
            
            return {
                "success": True,
                "response": error_response,
                "conversation_history": conversation_history
            }
    
    def _handle_order_confirmation(self, user_id: int, message: str, analysis: Dict, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Handle order confirmation and place the order"""
        try:
            # Look for medicine info in recent conversation
            medicine_info = None
            for msg in reversed(conversation_history):
                if msg.get("role") == "assistant" and "Order Details:" in msg.get("content", ""):
                    # Extract medicine info from the previous response
                    content = msg.get("content", "")
                    # This is a simplified extraction - in production you'd want more robust parsing
                    medicine_info = self._extract_medicine_from_response(content)
                    break
            
            if not medicine_info:
                response = "I'm sorry, but I don't have the medicine details to place the order. Please start over with a new medicine request."
                conversation_history.append({
                    "role": "user",
                    "content": message
                })
                conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                
                return {
                    "success": True,
                    "response": response,
                    "conversation_history": conversation_history
                }
            
            # Place the order
            medicine = Medicine.objects.get(id=medicine_info["id"])
            quantity = medicine_info["quantity"]
            
            # Check availability again
            if medicine.available_quantity < quantity:
                response = f"Sorry, we only have {medicine.available_quantity} {medicine.unit} of {medicine.name} available. Please adjust your quantity or choose another medicine."
                conversation_history.append({
                    "role": "user",
                    "content": message
                })
                conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                
                return {
                    "success": True,
                    "response": response,
                    "conversation_history": conversation_history
                }
            
            # Create order
            order = Order.objects.create(
                user_id=user_id,
                status='confirmed',
                total_amount=medicine.price_per_unit * quantity,
                estimated_delivery=datetime.now().date() + timedelta(days=3)
            )
            
            # Create order item
            OrderItem.objects.create(
                order=order,
                medicine=medicine,
                quantity=quantity,
                unit_price=medicine.price_per_unit,
                total_price=medicine.price_per_unit * quantity
            )
            
            # Update medicine quantity
            medicine.available_quantity -= quantity
            medicine.save()
            
            # Generate response
            response = f"""
            🎉 Order Placed Successfully!
            
            📋 Order Details:
            • Order ID: {order.short_order_id}
            • Medicine: {medicine.name}
            • Quantity: {quantity} {medicine.unit}
            • Total Amount: ₹{order.total_amount}
            • Status: {order.status.title()}
            
            📅 Delivery Information:
            • Estimated Delivery: {order.estimated_delivery.strftime('%B %d, %Y')} (3 working days)
            • Order Date: {order.created_at.strftime('%B %d, %Y at %I:%M %p')}
            
            📞 Next Steps:
            • You will receive a confirmation email shortly
            • Our team will process your order within 24 hours
            • You can track your order using Order ID: {order.short_order_id}
            
            Thank you for choosing our pharmacy! Is there anything else I can help you with?
            """
            
            conversation_history.append({
                "role": "user",
                "content": message
            })
            conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            return {
                "success": True,
                "response": response,
                "conversation_history": conversation_history,
                "order_created": order.short_order_id
            }
            
        except Exception as e:
            error_response = f"I apologize, but there was an error placing your order. Please try again or contact our support team. Error: {str(e)}"
            conversation_history.append({
                "role": "user",
                "content": message
            })
            conversation_history.append({
                "role": "assistant",
                "content": error_response
            })
            
            return {
                "success": True,
                "response": error_response,
                "conversation_history": conversation_history
            }
    
    def _extract_medicine_from_response(self, content: str) -> Optional[Dict]:
        """Extract medicine information from assistant response"""
        try:
            # This is a simplified extraction - in production you'd want more robust parsing
            lines = content.split('\n')
            medicine_info = {}
            
            for line in lines:
                if 'Medicine:' in line:
                    medicine_info['name'] = line.split('Medicine:')[1].strip()
                elif 'Quantity:' in line:
                    qty_text = line.split('Quantity:')[1].strip()
                    medicine_info['quantity'] = int(qty_text.split()[0])
                elif 'Total Cost:' in line:
                    cost_text = line.split('Total Cost:')[1].strip()
                    medicine_info['total_cost'] = float(cost_text.replace('₹', ''))
            
            # Get medicine from database
            if 'name' in medicine_info:
                medicine = Medicine.objects.filter(name__icontains=medicine_info['name']).first()
                if medicine:
                    medicine_info['id'] = medicine.id
                    return medicine_info
            
            return None
        except Exception as e:
            print(f"Error extracting medicine info: {e}")
            return None
    
    def _handle_general_chat(self, message: str, conversation_history: List[Dict]) -> Dict[str, Any]:
        """Handle general medicine-related conversations"""
        medical_prompt = f"""
        You are a helpful medical pharmacy assistant. The user is asking: "{message}"
        
        Provide helpful information about:
        - Medicine information and details
        - General health advice (but always recommend consulting a doctor)
        - Pharmacy services
        - Ordering process
        
        Be friendly, professional, and always remind users to consult healthcare professionals for medical advice.
        Keep responses concise but informative.
        """
        
        try:
            response = llm.invoke(medical_prompt)
            ai_response = response.content
            
            conversation_history.append({
                "role": "user",
                "content": message
            })
            conversation_history.append({
                "role": "assistant",
                "content": ai_response
            })
            
            return {
                "success": True,
                "response": ai_response,
                "conversation_history": conversation_history
            }
        except Exception as e:
            fallback_response = "I'm here to help with your medical and pharmacy needs. How can I assist you today?"
            conversation_history.append({
                "role": "user",
                "content": message
            })
            conversation_history.append({
                "role": "assistant",
                "content": fallback_response
            })
            
            return {
                "success": True,
                "response": fallback_response,
                "conversation_history": conversation_history
            }


# Create a global instance
simple_medical_agent = SimpleMedicalAgent()

