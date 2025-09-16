# import re
# import json
# from datetime import datetime, timedelta
# from typing import Dict, Any, List, Optional, TypedDict
# from langgraph.graph import StateGraph, END
# from langchain_core.messages import HumanMessage, AIMessage
# from .models import Medicine, Order, OrderItem
# from .ai_core import llm


# class AgentState(TypedDict):
#     """State for the medical agent"""
#     messages: List[Dict[str, str]]
#     user_id: int
#     current_medicine: Optional[str]
#     requested_quantity: Optional[int]
#     medicine_found: Optional[Medicine]
#     order_created: Optional[Order]
#     conversation_context: str
#     query_type: Optional[str]
#     next_action: str


# class MedicalAgent:
#     def __init__(self):
#         self.graph = self._build_graph()
    
#     def _build_graph(self) -> StateGraph:
#         """Build the LangGraph workflow"""
#         workflow = StateGraph(AgentState)
        
#         # Add nodes
#         workflow.add_node("analyze", self._analyze_message)
#         workflow.add_node("check_availability", self._check_availability)
#         workflow.add_node("check_stock", self._check_stock)
#         workflow.add_node("medicine_info", self._medicine_info)
#         workflow.add_node("place_order", self._place_order)
#         workflow.add_node("general_chat", self._general_chat)
        
#         # Add edges
#         workflow.set_entry_point("analyze")
        
#         workflow.add_conditional_edges(
#             "analyze",
#             self._route_after_analysis,
#             {
#                 "check_availability": "check_availability",
#                 "check_stock": "check_stock",
#                 "medicine_info": "medicine_info",
#                 "place_order": "place_order", 
#                 "general_chat": "general_chat",
#                 "end": END
#             }
#         )
        
#         workflow.add_edge("check_availability", END)
#         workflow.add_edge("check_stock", END)
#         workflow.add_edge("medicine_info", END)
#         workflow.add_edge("place_order", END)
#         workflow.add_edge("general_chat", END)
        
#         return workflow.compile()
    
#     def _analyze_message(self, state: AgentState) -> AgentState:
#         """Analyze user message to determine intent and extract information"""
#         # Get the last user message from the conversation
#         last_message = ""
#         for msg in reversed(state["messages"]):
#             if msg.get("role") == "user":
#                 last_message = msg.get("content", "")
#                 break
        
#         # Get conversation context for better analysis
#         conversation_context = ""
#         for msg in state["messages"][-5:]:  # Look at last 5 messages for context
#             if msg.get("role") == "assistant" and "Order Details:" in msg.get("content", ""):
#                 conversation_context = msg.get("content", "")
#                 break
        
#         # Extract medicine name and quantity using LLM
#         analysis_prompt = f"""
#         Analyze this user message and extract information about medicine queries and ordering:
        
#         User message: "{last_message}"
        
#         Previous conversation context (if any):
#         {conversation_context}
        
#         Extract:
#         1. Medicine name (if mentioned in current message OR if this is a confirmation for a previous order)
#         2. Quantity requested (if mentioned in current message OR if this is a confirmation for a previous order)
#         3. Intent: "order", "purchase", "buy", "check_availability", "check_stock", "medicine_info", "general_info", or "other"
#         4. Confirmation intent: Check if user is confirming/accepting an order. Look for:
#            - Direct confirmations: "yes", "yeah", "yep", "sure", "ok", "okay", "confirm", "book", "place order"
#            - Positive responses: "I would like to order", "I want to order", "go ahead", "proceed", "let's do it"
#            - Agreement phrases: "that sounds good", "I'll take it", "I'll order it", "please proceed"
#            - Set to "yes" if any of these patterns are found, "no" for rejections, or null if unclear
#         5. Query type: "stock", "price", "info", "search", "category", "manufacturer" (for medicine metadata queries)
        
#         IMPORTANT: If the user is confirming an order (any positive response) and there's a previous order context, 
#         extract the medicine name and quantity from the previous context, not just the current message.
        
#         Respond in JSON format:
#         {{
#             "medicine_name": "extracted medicine name or null",
#             "quantity": extracted_quantity_or_null,
#             "intent": "order/purchase/buy/check_availability/check_stock/medicine_info/general_info/other",
#             "confirmation": "yes/no or null",
#             "query_type": "stock/price/info/search/category/manufacturer or null",
#             "needs_quantity": true_if_quantity_needed_but_not_provided
#         }}
#         """
        
#         try:
#             response = llm.invoke(analysis_prompt)
            
#             # Clean the response content
#             content = response.content.strip()
#             if content.startswith('```json'):
#                 content = content[7:]
#             if content.endswith('```'):
#                 content = content[:-3]
#             content = content.strip()
            
#             analysis = json.loads(content)
            
#             state["current_medicine"] = analysis.get("medicine_name")
#             state["requested_quantity"] = analysis.get("quantity")
#             state["conversation_context"] = analysis.get("intent", "other")
#             state["query_type"] = analysis.get("query_type")
            
#             # Check if this is a confirmation for an existing order
#             if analysis.get("confirmation") == "yes":
#                 state["conversation_context"] = "confirm_order"
            
#             # Check if user is asking for general medicine info
#             if analysis.get("intent") in ["general_info", "medicine_info"]:
#                 state["conversation_context"] = "medicine_info"
            
#             # Check if user is asking about stock specifically
#             if analysis.get("intent") in ["check_availability", "check_stock"]:
#                 state["conversation_context"] = "check_stock"
                
#         except Exception as e:
#             print(f"Error in analysis: {e}")
#             # Fallback analysis based on keywords
#             message_lower = last_message.lower()
            
#             # Check for medicine names (expanded list)
#             medicine_names = ['azithromycin', 'paracetamol', 'aspirin', 'ibuprofen', 'amoxicillin', 'metformin', 'omeprazole', 'ceftriaxone', 'doxycycline', 'ciprofloxacin']
#             found_medicine = None
#             for med in medicine_names:
#                 if med in message_lower:
#                     found_medicine = med
#                     break
            
#             # Check for quantities
#             import re
#             quantity_match = re.search(r'(\d+)', last_message)
#             quantity = int(quantity_match.group(1)) if quantity_match else 1
            
#             # Check for confirmation words and phrases
#             confirmation_patterns = [
#                 'yes', 'yeah', 'yep', 'sure', 'ok', 'okay', 'confirm', 'book', 'place order',
#                 'i would like to order', 'i want to order', 'go ahead', 'proceed', 'let\'s do it',
#                 'that sounds good', 'i\'ll take it', 'i\'ll order it', 'please proceed',
#                 'sounds good', 'i\'ll go with that', 'i\'ll take that', 'i\'ll order that'
#             ]
#             is_confirmation = any(pattern in message_lower for pattern in confirmation_patterns)
            
#             # If it's a confirmation and we have conversation context, try to extract medicine from context
#             if is_confirmation and conversation_context:
#                 # Try to extract medicine from previous order context
#                 medicine_match = re.search(r'Medicine:\s*([^\n•]+)', conversation_context)
#                 if medicine_match:
#                     found_medicine = medicine_match.group(1).strip().lower()
                
#                 quantity_match = re.search(r'Quantity:\s*(\d+)', conversation_context)
#                 if quantity_match:
#                     quantity = int(quantity_match.group(1))
            
#             if is_confirmation:
#                 state["conversation_context"] = "confirm_order"
#                 if found_medicine:
#                     state["current_medicine"] = found_medicine
#                     state["requested_quantity"] = quantity
#             elif any(word in message_lower for word in ['buy', 'purchase', 'order', 'want']) and found_medicine:
#                 state["conversation_context"] = "order"
#                 state["current_medicine"] = found_medicine
#                 state["requested_quantity"] = quantity
#             elif found_medicine:
#                 state["conversation_context"] = "check_availability"
#                 state["current_medicine"] = found_medicine
#                 state["requested_quantity"] = quantity
#             else:
#                 state["conversation_context"] = "general_chat"
        
#         return state
    
#     def _route_after_analysis(self, state: AgentState) -> str:
#         """Route to appropriate node based on analysis"""
#         context = state["conversation_context"]
        
#         if context == "confirm_order":
#             return "place_order"
#         elif context in ["order", "purchase", "buy"] and state["current_medicine"]:
#             return "check_availability"
#         elif context == "check_stock" and state["current_medicine"]:
#             return "check_stock"
#         elif context == "medicine_info" and state["current_medicine"]:
#             return "medicine_info"
#         elif context in ["general_info", "general_chat"]:
#             return "general_chat"
#         else:
#             return "general_chat"
    
#     def _check_availability(self, state: AgentState) -> AgentState:
#         """Check medicine availability and provide details"""
#         try:
#             medicine_name = state["current_medicine"]
#             requested_qty = state["requested_quantity"] or 1
            
#             # Search for medicine (case-insensitive)
#             medicines = Medicine.objects.filter(
#                 name__icontains=medicine_name,
#                 is_active=True
#             )
            
#             if not medicines.exists():
#                 # Try searching by generic name
#                 medicines = Medicine.objects.filter(
#                     generic_name__icontains=medicine_name,
#                     is_active=True
#                 )
            
#             if medicines.exists():
#                 medicine = medicines.first()
#                 state["medicine_found"] = medicine
                
#                 if medicine.available_quantity >= requested_qty:
#                     # Medicine is available
#                     total_cost = medicine.price_per_unit * requested_qty
                    
#                     response = f"""
#                     ✅ Great news! {medicine.name} is available in our inventory.
                    
#                     📋 Order Details:
#                     • Medicine: {medicine.name}
#                     • Quantity: {requested_qty} {medicine.unit}
#                     • Price per {medicine.unit}: ₹{medicine.price_per_unit}
#                     • Total Cost: ₹{total_cost}
                    
#                     💊 Additional Information:
#                     • Generic Name: {medicine.generic_name or 'N/A'}
#                     • Manufacturer: {medicine.manufacturer or 'N/A'}
#                     • Category: {medicine.category or 'N/A'}
#                     • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}
                    
#                     Would you like to place this order? Please confirm by saying 'Yes' or 'Book this order'.
#                     """
#                 else:
#                     # Limited quantity available
#                     response = f"""
#                     ⚠️ {medicine.name} is available but we only have {medicine.available_quantity} {medicine.unit} in stock.
                    
#                     You requested {requested_qty} {medicine.unit}, but we can only provide {medicine.available_quantity} {medicine.unit}.
                    
#                     Would you like to:
#                     1. Order the available quantity ({medicine.available_quantity} {medicine.unit})
#                     2. Wait for restocking
#                     3. Look for alternatives
                    
#                     Please let me know your preference.
#                     """
#             else:
#                 # Medicine not found
#                 response = f"""
#                 ❌ Sorry, we don't have '{medicine_name}' in our current inventory.
                
#                 Here are some suggestions:
#                 • Please check the spelling of the medicine name
#                 • Try searching with the generic name
#                 • Ask me about similar medicines in the same category
                
#                 Would you like me to help you find alternatives or check for similar medicines?
#                 """
            
#             # Add AI response to messages
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": response
#             })
            
#         except Exception as e:
#             error_response = f"I apologize, but I encountered an error while checking the medicine availability. Please try again or contact support."
#             state["messages"].append({
#                 "role": "assistant", 
#                 "content": error_response
#             })
        
#         return state
    
#     def _check_stock(self, state: AgentState) -> AgentState:
#         """Check medicine stock specifically"""
#         try:
#             medicine_name = state["current_medicine"]
            
#             # Search for medicine (case-insensitive)
#             medicines = Medicine.objects.filter(
#                 name__icontains=medicine_name,
#                 is_active=True
#             )
            
#             if not medicines.exists():
#                 # Try searching by generic name
#                 medicines = Medicine.objects.filter(
#                     generic_name__icontains=medicine_name,
#                     is_active=True
#                 )
            
#             if medicines.exists():
#                 medicine = medicines.first()
#                 state["medicine_found"] = medicine
                
#                 # Provide detailed stock information
#                 stock_status = "✅ In Stock" if medicine.available_quantity > 0 else "❌ Out of Stock"
                
#                 response = f"""
#                 📊 Stock Information for {medicine.name}
                
#                 {stock_status}
#                 • Available Quantity: {medicine.available_quantity} {medicine.unit}
#                 • Price per {medicine.unit}: ₹{medicine.price_per_unit}
#                 • Status: {'Active' if medicine.is_active else 'Inactive'}
                
#                 💊 Additional Details:
#                 • Generic Name: {medicine.generic_name or 'N/A'}
#                 • Manufacturer: {medicine.manufacturer or 'N/A'}
#                 • Category: {medicine.category or 'N/A'}
#                 • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}
                
#                 {'Would you like to order this medicine?' if medicine.available_quantity > 0 else 'This medicine is currently out of stock. Would you like to be notified when it\'s back in stock?'}
#                 """
#             else:
#                 # Medicine not found
#                 response = f"""
#                 ❌ Medicine '{medicine_name}' not found in our inventory.
                
#                 Here are some suggestions:
#                 • Please check the spelling of the medicine name
#                 • Try searching with the generic name
#                 • Ask me about similar medicines in the same category
                
#                 Would you like me to help you find alternatives or search for similar medicines?
#                 """
            
#             # Add AI response to messages
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": response
#             })
            
#         except Exception as e:
#             error_response = f"I apologize, but I encountered an error while checking the medicine stock. Please try again or contact support."
#             state["messages"].append({
#                 "role": "assistant", 
#                 "content": error_response
#             })
        
#         return state
    
#     def _medicine_info(self, state: AgentState) -> AgentState:
#         """Provide detailed medicine information"""
#         try:
#             medicine_name = state["current_medicine"]
            
#             # Search for medicine (case-insensitive)
#             medicines = Medicine.objects.filter(
#                 name__icontains=medicine_name,
#                 is_active=True
#             )
            
#             if not medicines.exists():
#                 # Try searching by generic name
#                 medicines = Medicine.objects.filter(
#                     generic_name__icontains=medicine_name,
#                     is_active=True
#                 )
            
#             if medicines.exists():
#                 medicine = medicines.first()
#                 state["medicine_found"] = medicine
                
#                 # Provide comprehensive medicine information
#                 response = f"""
#                 💊 Medicine Information: {medicine.name}
                
#                 📋 Basic Details:
#                 • Generic Name: {medicine.generic_name or 'N/A'}
#                 • Manufacturer: {medicine.manufacturer or 'N/A'}
#                 • Category: {medicine.category or 'N/A'}
#                 • Unit: {medicine.unit}
                
#                 💰 Pricing & Availability:
#                 • Price per {medicine.unit}: ₹{medicine.price_per_unit}
#                 • Available Quantity: {medicine.available_quantity} {medicine.unit}
#                 • Stock Status: {'✅ In Stock' if medicine.available_quantity > 0 else '❌ Out of Stock'}
                
#                 📝 Additional Information:
#                 • Description: {medicine.description or 'No description available'}
#                 • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}
#                 • Status: {'Active' if medicine.is_active else 'Inactive'}
#                 • Last Updated: {medicine.updated_at.strftime('%B %d, %Y at %I:%M %p')}
                
#                 {'Would you like to order this medicine?' if medicine.available_quantity > 0 else 'This medicine is currently out of stock.'}
#                 """
#             else:
#                 # Medicine not found
#                 response = f"""
#                 ❌ Medicine '{medicine_name}' not found in our inventory.
                
#                 Here are some suggestions:
#                 • Please check the spelling of the medicine name
#                 • Try searching with the generic name
#                 • Ask me about similar medicines in the same category
                
#                 Would you like me to help you find alternatives or search for similar medicines?
#                 """
            
#             # Add AI response to messages
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": response
#             })
            
#         except Exception as e:
#             error_response = f"I apologize, but I encountered an error while retrieving medicine information. Please try again or contact support."
#             state["messages"].append({
#                 "role": "assistant", 
#                 "content": error_response
#             })
        
#         return state
    
#     def _place_order(self, state: AgentState) -> AgentState:
#         """Place the order and create database entries"""
#         try:
#             # If medicine_found is not set, try to find it from conversation history
#             if not state["medicine_found"]:
#                 # Look for medicine in conversation history by analyzing previous AI responses
#                 medicine_name = None
#                 quantity = None
                
#                 # Search through conversation history for order details
#                 for msg in reversed(state["messages"]):
#                     if msg.get("role") == "assistant":
#                         content = msg.get("content", "")
#                         # Look for order details in AI responses
#                         if "Order Details:" in content and "Medicine:" in content:
#                             # Extract medicine name from the order details
#                             import re
#                             medicine_match = re.search(r'Medicine:\s*([^\n•]+)', content)
#                             if medicine_match:
#                                 medicine_name = medicine_match.group(1).strip()
                            
#                             # Extract quantity from the order details
#                             quantity_match = re.search(r'Quantity:\s*(\d+)', content)
#                             if quantity_match:
#                                 quantity = int(quantity_match.group(1))
#                             break
                
#                 # If not found in AI responses, try to extract from user messages
#                 if not medicine_name:
#                     for msg in reversed(state["messages"]):
#                         if msg.get("role") == "user":
#                             message_lower = msg.get("content", "").lower()
#                             # Look for medicine names in user messages
#                             medicine_names = ['azithromycin', 'paracetamol', 'aspirin', 'ibuprofen', 'amoxicillin', 'metformin', 'omeprazole']
#                             for med in medicine_names:
#                                 if med in message_lower:
#                                     medicine_name = med
#                                     break
#                             if medicine_name:
#                                 break
                
#                 if medicine_name:
#                     # Search for the medicine
#                     medicines = Medicine.objects.filter(
#                         name__icontains=medicine_name,
#                         is_active=True
#                     )
#                     if not medicines.exists():
#                         medicines = Medicine.objects.filter(
#                             generic_name__icontains=medicine_name,
#                             is_active=True
#                         )
                    
#                     if medicines.exists():
#                         state["medicine_found"] = medicines.first()
#                         if quantity:
#                             state["requested_quantity"] = quantity
#                     else:
#                         response = f"I'm sorry, but I couldn't find '{medicine_name}' in our inventory. Please check the medicine name and try again."
#                         state["messages"].append({"role": "assistant", "content": response})
#                         return state
#                 else:
#                     response = "I'm sorry, but I don't have the medicine details to place the order. Please start over with a new medicine request."
#                     state["messages"].append({"role": "assistant", "content": response})
#                     return state
            
#             medicine = state["medicine_found"]
#             quantity = state["requested_quantity"] or 1
            
#             # Enhanced validation
#             if quantity <= 0:
#                 response = "Please specify a valid quantity greater than 0."
#                 state["messages"].append({"role": "assistant", "content": response})
#                 return state
            
#             if quantity > 100:  # Reasonable limit
#                 response = "For orders larger than 100 units, please contact our support team directly for bulk pricing and availability."
#                 state["messages"].append({"role": "assistant", "content": response})
#                 return state
            
#             # Check availability again before placing order
#             if medicine.available_quantity < quantity:
#                 response = f"""
#                 ⚠️ Insufficient Stock Available
                
#                 You requested: {quantity} {medicine.unit}
#                 Available: {medicine.available_quantity} {medicine.unit}
                
#                 Would you like to:
#                 1. Order the available quantity ({medicine.available_quantity} {medicine.unit})
#                 2. Wait for restocking
#                 3. Look for alternatives
                
#                 Please let me know your preference.
#                 """
#                 state["messages"].append({"role": "assistant", "content": response})
#                 return state
            
#             # Note: We'll proceed with the order even if prescription is required
#             # The prescription can be handled during checkout/verification
            
#             # Calculate total cost
#             total_cost = medicine.price_per_unit * quantity
            
#             # Create order with enhanced details
#             order = Order.objects.create(
#                 user_id=state["user_id"],
#                 status='pending',  # Start as pending for better flow
#                 total_amount=total_cost,
#                 estimated_delivery=datetime.now().date() + timedelta(days=3),
#                 notes=f"Order placed via medical chatbot for {medicine.name}"
#             )
            
#             # Create order item
#             OrderItem.objects.create(
#                 order=order,
#                 medicine=medicine,
#                 quantity=quantity,
#                 unit_price=medicine.price_per_unit,
#                 total_price=total_cost
#             )
            
#             # Update medicine quantity
#             medicine.available_quantity -= quantity
#             medicine.save()
            
#             # Update order status to confirmed after successful inventory update
#             order.status = 'confirmed'
#             order.save()
            
#             state["order_created"] = order
            
#             # Generate enhanced response
#             prescription_note = ""
#             if medicine.prescription_required:
#                 prescription_note = f"""
            
#             📋 Important: Prescription Required
#             • This medicine requires a valid prescription
#             • Please have your prescription ready for verification
#             • Our team will contact you for prescription verification before processing
#             """
            
#             response = f"""
#             🎉 Order Placed Successfully!
            
#             📋 Order Summary:
#             • Order ID: {order.short_order_id}
#             • Medicine: {medicine.name}
#             • Generic Name: {medicine.generic_name or 'N/A'}
#             • Quantity: {quantity} {medicine.unit}
#             • Unit Price: ₹{medicine.price_per_unit}
#             • Total Amount: ₹{total_cost}
#             • Status: {order.status.title()}
            
#             📅 Delivery Information:
#             • Estimated Delivery: {order.estimated_delivery.strftime('%B %d, %Y')} (3 working days)
#             • Order Date: {order.created_at.strftime('%B %d, %Y at %I:%M %p')}
            
#             📞 Next Steps:
#             • You will receive a confirmation email shortly
#             • Our team will process your order within 24 hours
#             • You can track your order using Order ID: {order.short_order_id}
#             • Keep your order ID for reference: {order.short_order_id}
            
#             💊 Medicine Details:
#             • Manufacturer: {medicine.manufacturer or 'N/A'}
#             • Category: {medicine.category or 'N/A'}
#             • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}{prescription_note}
            
#             Thank you for choosing our pharmacy! Is there anything else I can help you with?
#             """
            
#             state["messages"].append({"role": "assistant", "content": response})
            
#         except Exception as e:
#             error_response = f"""
#             ❌ Order Placement Failed
            
#             I apologize, but there was an error placing your order. This could be due to:
#             • Inventory changes since your last check
#             • System temporary unavailability
#             • Network connectivity issues
            
#             Please try again in a few moments, or contact our support team for assistance.
            
#             Error details: {str(e)}
#             """
#             state["messages"].append({"role": "assistant", "content": error_response})
        
#         return state
    
#     def _general_chat(self, state: AgentState) -> AgentState:
#         """Handle general medicine-related conversations"""
#         # Get the last user message from the conversation
#         last_message = ""
#         for msg in reversed(state["messages"]):
#             if msg.get("role") == "user":
#                 last_message = msg.get("content", "")
#                 break
        
#         # Check if user is asking about categories, manufacturers, or bulk search
#         if any(keyword in last_message.lower() for keyword in ['category', 'categories', 'type', 'types']):
#             return self._handle_category_query(state)
#         elif any(keyword in last_message.lower() for keyword in ['manufacturer', 'brand', 'company']):
#             return self._handle_manufacturer_query(state)
#         elif any(keyword in last_message.lower() for keyword in ['list', 'show', 'all medicines', 'available']):
#             return self._handle_bulk_search(state)
#         else:
#             # Create a medical assistant prompt
#             medical_prompt = f"""
#             You are a helpful medical pharmacy assistant. The user is asking: "{last_message}"
            
#             Provide helpful information about:
#             - Medicine information and details
#             - General health advice (but always recommend consulting a doctor)
#             - Pharmacy services
#             - Ordering process
#             - Stock availability
#             - Medicine categories and manufacturers
            
#             Be friendly, professional, and always remind users to consult healthcare professionals for medical advice.
#             Keep responses concise but informative.
#             """
            
#             try:
#                 response = llm.invoke(medical_prompt)
#                 state["messages"].append({
#                     "role": "assistant",
#                     "content": response.content
#                 })
#             except Exception as e:
#                 fallback_response = "I'm here to help with your medical and pharmacy needs. How can I assist you today?"
#                 state["messages"].append({
#                     "role": "assistant",
#                     "content": fallback_response
#                 })
        
#         return state
    
#     def _handle_category_query(self, state: AgentState) -> AgentState:
#         """Handle queries about medicine categories"""
#         try:
#             categories = Medicine.objects.filter(
#                 is_active=True,
#                 category__isnull=False
#             ).values_list('category', flat=True).distinct().order_by('category')
            
#             if categories:
#                 category_list = "\n".join([f"• {cat}" for cat in categories])
#                 response = f"""
#                 📋 Available Medicine Categories:
                
#                 {category_list}
                
#                 You can ask me about:
#                 • Medicines in a specific category
#                 • Stock availability by category
#                 • Popular medicines in each category
                
#                 Just tell me which category interests you!
#                 """
#             else:
#                 response = "I don't have category information available at the moment. Please try asking about specific medicines."
            
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": response
#             })
            
#         except Exception as e:
#             error_response = "I apologize, but I couldn't retrieve the category information. Please try again."
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": error_response
#             })
        
#         return state
    
#     def _handle_manufacturer_query(self, state: AgentState) -> AgentState:
#         """Handle queries about medicine manufacturers"""
#         try:
#             manufacturers = Medicine.objects.filter(
#                 is_active=True,
#                 manufacturer__isnull=False
#             ).values_list('manufacturer', flat=True).distinct().order_by('manufacturer')
            
#             if manufacturers:
#                 manufacturer_list = "\n".join([f"• {mfg}" for mfg in manufacturers])
#                 response = f"""
#                 🏭 Available Medicine Manufacturers:
                
#                 {manufacturer_list}
                
#                 You can ask me about:
#                 • Medicines from a specific manufacturer
#                 • Stock availability by manufacturer
#                 • Popular medicines from each manufacturer
                
#                 Just tell me which manufacturer interests you!
#                 """
#             else:
#                 response = "I don't have manufacturer information available at the moment. Please try asking about specific medicines."
            
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": response
#             })
            
#         except Exception as e:
#             error_response = "I apologize, but I couldn't retrieve the manufacturer information. Please try again."
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": error_response
#             })
        
#         return state
    
#     def _handle_bulk_search(self, state: AgentState) -> AgentState:
#         """Handle bulk medicine search queries"""
#         try:
#             # Get some sample medicines
#             medicines = Medicine.objects.filter(is_active=True)[:10]
            
#             if medicines:
#                 medicine_list = []
#                 for med in medicines:
#                     stock_status = "✅ In Stock" if med.available_quantity > 0 else "❌ Out of Stock"
#                     medicine_list.append(f"• {med.name} - ₹{med.price_per_unit} - {stock_status}")
                
#                 medicine_text = "\n".join(medicine_list)
#                 response = f"""
#                 💊 Sample of Available Medicines:
                
#                 {medicine_text}
                
#                 📊 Quick Stats:
#                 • Total Active Medicines: {Medicine.objects.filter(is_active=True).count()}
#                 • In Stock: {Medicine.objects.filter(is_active=True, available_quantity__gt=0).count()}
#                 • Out of Stock: {Medicine.objects.filter(is_active=True, available_quantity=0).count()}
                
#                 You can:
#                 • Ask about specific medicines
#                 • Search by category or manufacturer
#                 • Check stock availability
#                 • Get detailed medicine information
                
#                 What would you like to know more about?
#                 """
#             else:
#                 response = "I don't have any medicines in the database at the moment. Please contact support."
            
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": response
#             })
            
#         except Exception as e:
#             error_response = "I apologize, but I couldn't retrieve the medicine information. Please try again."
#             state["messages"].append({
#                 "role": "assistant",
#                 "content": error_response
#             })
        
#         return state
    
#     def process_message(self, user_id: int, message: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
#         """Process a user message and return the response"""
#         if conversation_history is None:
#             conversation_history = []
        
#         # Add the current message to conversation history
#         conversation_history.append({
#             "role": "user",
#             "content": message
#         })
        
#         # Create initial state with conversation history
#         initial_state: AgentState = {
#             "messages": conversation_history,
#             "user_id": user_id,
#             "current_medicine": None,
#             "requested_quantity": None,
#             "medicine_found": None,
#             "order_created": None,
#             "conversation_context": "",
#             "query_type": None,
#             "next_action": "analyze"
#         }
        
#         # Run the graph
#         try:
#             final_state = self.graph.invoke(initial_state)
            
#             # Handle both dict and object state formats
#             if hasattr(final_state, 'messages'):
#                 messages = final_state.messages
#                 order_created = final_state.order_created
#             else:
#                 messages = final_state["messages"]
#                 order_created = final_state["order_created"]
            
#             return {
#                 "success": True,
#                 "response": messages[-1]["content"],
#                 "conversation_history": messages,
#                 "order_created": order_created.short_order_id if order_created else None
#             }
#         except Exception as e:
#             return {
#                 "success": False,
#                 "response": "I apologize, but I encountered an error. Please try again.",
#                 "conversation_history": conversation_history,
#                 "error": str(e)
#             }


# # Create a global instance
# medical_agent = MedicalAgent()

import re
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, TypedDict
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from .models import Medicine, Order, OrderItem
from .ai_core import llm
from django.contrib.auth import get_user_model

User = get_user_model()


class AgentState(TypedDict):
    """State for the medical agent"""
    messages: List[Dict[str, str]]
    user_id: int
    current_medicine: Optional[str]
    requested_quantity: Optional[int]
    medicine_found: Optional[Medicine]
    order_created: Optional[Order]
    conversation_context: str
    query_type: Optional[str]
    next_action: str


class MedicalAgent:
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze", self._analyze_message)
        workflow.add_node("check_availability", self._check_availability)
        workflow.add_node("check_stock", self._check_stock)
        workflow.add_node("medicine_info", self._medicine_info)
        workflow.add_node("place_order", self._place_order)
        workflow.add_node("order_info", self._order_info)  # New node
        workflow.add_node("general_chat", self._general_chat)
        
        # Add edges
        workflow.set_entry_point("analyze")
        
        workflow.add_conditional_edges(
            "analyze",
            self._route_after_analysis,
            {
                "check_availability": "check_availability",
                "check_stock": "check_stock",
                "medicine_info": "medicine_info",
                "place_order": "place_order",
                "order_info": "order_info",  # New route
                "general_chat": "general_chat",
                "end": END
            }
        )
        
        workflow.add_edge("check_availability", END)
        workflow.add_edge("check_stock", END)
        workflow.add_edge("medicine_info", END)
        workflow.add_edge("place_order", END)
        workflow.add_edge("order_info", END)  # New edge
        workflow.add_edge("general_chat", END)
        
        return workflow.compile()
    
    def _analyze_message(self, state: AgentState) -> AgentState:
        """Analyze user message to determine intent and extract information"""
        # Get the last user message from the conversation
        last_message = ""
        for msg in reversed(state["messages"]):
            if msg.get("role") == "user":
                last_message = msg.get("content", "")
                break
        
        # Get conversation context for better analysis
        conversation_context = ""
        for msg in state["messages"][-5:]:  # Look at last 5 messages for context
            if msg.get("role") == "assistant" and "Order Details:" in msg.get("content", ""):
                conversation_context = msg.get("content", "")
                break
        
        # Extract medicine name and quantity using LLM
        analysis_prompt = f"""
        Analyze this user message and extract information about medicine queries and ordering:
        
        User message: "{last_message}"
        
        Previous conversation context (if any):
        {conversation_context}
        
        Extract:
        1. Medicine name (if mentioned in current message OR if this is a confirmation for a previous order)
        2. Quantity requested (if mentioned in current message OR if this is a confirmation for a previous order)
        3. Intent: "order", "purchase", "buy", "check_availability", "check_stock", "medicine_info", "general_info", "order_info", or "other"
        4. Confirmation intent: Check if user is confirming/accepting an order. Look for:
           - Direct confirmations: "yes", "yeah", "yep", "sure", "ok", "okay", "confirm", "book", "place order"
           - Positive responses: "I would like to order", "I want to order", "go ahead", "proceed", "let's do it"
           - Agreement phrases: "that sounds good", "I'll take it", "I'll order it", "please proceed"
           - Set to "yes" if any of these patterns are found, "no" for rejections, or null if unclear
        5. Query type: "stock", "price", "info", "search", "category", "manufacturer", "my_orders", "order_status", "order_history" (for medicine metadata queries)
        6. Order information queries: Check if user is asking about orders. Look for:
           - "my orders", "order history", "order status", "check order", "view orders"
           - "track order", "order details", "recent orders", "past orders"
           - Specific order ID references
        
        IMPORTANT: If the user is confirming an order (any positive response) and there's a previous order context, 
        extract the medicine name and quantity from the previous context, not just the current message.
        
        If the user is asking about orders/order information, set intent to "order_info".
        
        Respond in JSON format:
        {{
            "medicine_name": "extracted medicine name or null",
            "quantity": extracted_quantity_or_null,
            "intent": "order/purchase/buy/check_availability/check_stock/medicine_info/general_info/order_info/other",
            "confirmation": "yes/no or null",
            "query_type": "stock/price/info/search/category/manufacturer/my_orders/order_status/order_history or null",
            "needs_quantity": true_if_quantity_needed_but_not_provided,
            "order_query": true_if_asking_about_orders_else_false
        }}
        """
        
        try:
            response = llm.invoke(analysis_prompt)
            
            # Clean the response content
            content = response.content.strip()
            if content.startswith('```json'):
                content = content[7:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            analysis = json.loads(content)
            
            state["current_medicine"] = analysis.get("medicine_name")
            state["requested_quantity"] = analysis.get("quantity")
            state["conversation_context"] = analysis.get("intent", "other")
            state["query_type"] = analysis.get("query_type")
            
            # Check if this is a confirmation for an existing order
            if analysis.get("confirmation") == "yes":
                state["conversation_context"] = "confirm_order"
            
            # Check if user is asking for general medicine info
            if analysis.get("intent") in ["general_info", "medicine_info"]:
                state["conversation_context"] = "medicine_info"
            
            # Check if user is asking about stock specifically
            if analysis.get("intent") in ["check_availability", "check_stock"]:
                state["conversation_context"] = "check_stock"
                
            # Check if user is asking about order information
            if analysis.get("intent") == "order_info" or analysis.get("order_query"):
                state["conversation_context"] = "order_info"
                
        except Exception as e:
            print(f"Error in analysis: {e}")
            # Fallback analysis based on keywords
            message_lower = last_message.lower()
            
            # Check for order-related queries
            order_keywords = [
                'my orders', 'order history', 'order status', 'check order', 'view orders',
                'track order', 'order details', 'recent orders', 'past orders', 'my order'
            ]
            
            if any(keyword in message_lower for keyword in order_keywords):
                state["conversation_context"] = "order_info"
                return state
            
            # Check for medicine names (expanded list)
            medicine_names = ['azithromycin', 'paracetamol', 'aspirin', 'ibuprofen', 'amoxicillin', 'metformin', 'omeprazole', 'ceftriaxone', 'doxycycline', 'ciprofloxacin']
            found_medicine = None
            for med in medicine_names:
                if med in message_lower:
                    found_medicine = med
                    break
            
            # Check for quantities
            import re
            quantity_match = re.search(r'(\d+)', last_message)
            quantity = int(quantity_match.group(1)) if quantity_match else 1
            
            # Check for confirmation words and phrases
            confirmation_patterns = [
                'yes', 'yeah', 'yep', 'sure', 'ok', 'okay', 'confirm', 'book', 'place order',
                'i would like to order', 'i want to order', 'go ahead', 'proceed', 'let\'s do it',
                'that sounds good', 'i\'ll take it', 'i\'ll order it', 'please proceed',
                'sounds good', 'i\'ll go with that', 'i\'ll take that', 'i\'ll order that'
            ]
            is_confirmation = any(pattern in message_lower for pattern in confirmation_patterns)
            
            # If it's a confirmation and we have conversation context, try to extract medicine from context
            if is_confirmation and conversation_context:
                # Try to extract medicine from previous order context
                medicine_match = re.search(r'Medicine:\s*([^\n•]+)', conversation_context)
                if medicine_match:
                    found_medicine = medicine_match.group(1).strip().lower()
                
                quantity_match = re.search(r'Quantity:\s*(\d+)', conversation_context)
                if quantity_match:
                    quantity = int(quantity_match.group(1))
            
            if is_confirmation:
                state["conversation_context"] = "confirm_order"
                if found_medicine:
                    state["current_medicine"] = found_medicine
                    state["requested_quantity"] = quantity
            elif any(word in message_lower for word in ['buy', 'purchase', 'order', 'want']) and found_medicine:
                state["conversation_context"] = "order"
                state["current_medicine"] = found_medicine
                state["requested_quantity"] = quantity
            elif found_medicine:
                state["conversation_context"] = "check_availability"
                state["current_medicine"] = found_medicine
                state["requested_quantity"] = quantity
            else:
                state["conversation_context"] = "general_chat"
        
        return state
    
    def _route_after_analysis(self, state: AgentState) -> str:
        """Route to appropriate node based on analysis"""
        context = state["conversation_context"]
        
        if context == "confirm_order":
            return "place_order"
        elif context in ["order", "purchase", "buy"] and state["current_medicine"]:
            return "check_availability"
        elif context == "check_stock" and state["current_medicine"]:
            return "check_stock"
        elif context == "medicine_info" and state["current_medicine"]:
            return "medicine_info"
        elif context == "order_info":
            return "order_info"
        elif context in ["general_info", "general_chat"]:
            return "general_chat"
        else:
            return "general_chat"
    
    def _check_availability(self, state: AgentState) -> AgentState:
        """Check medicine availability and provide details"""
        try:
            medicine_name = state["current_medicine"]
            requested_qty = state["requested_quantity"] or 1
            
            # Search for medicine (case-insensitive)
            medicines = Medicine.objects.filter(
                name__icontains=medicine_name,
                is_active=True
            )
            
            if not medicines.exists():
                # Try searching by generic name
                medicines = Medicine.objects.filter(
                    generic_name__icontains=medicine_name,
                    is_active=True
                )
            
            if medicines.exists():
                medicine = medicines.first()
                state["medicine_found"] = medicine
                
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
                else:
                    # Limited quantity available
                    response = f"""
                    ⚠️ {medicine.name} is available but we only have {medicine.available_quantity} {medicine.unit} in stock.
                    
                    You requested {requested_qty} {medicine.unit}, but we can only provide {medicine.available_quantity} {medicine.unit}.
                    
                    Would you like to:
                    1. Order the available quantity ({medicine.available_quantity} {medicine.unit})
                    2. Wait for restocking
                    3. Look for alternatives
                    
                    Please let me know your preference.
                    """
            else:
                # Medicine not found
                response = f"""
                ❌ Sorry, we don't have '{medicine_name}' in our current inventory.
                
                Here are some suggestions:
                • Please check the spelling of the medicine name
                • Try searching with the generic name
                • Ask me about similar medicines in the same category
                
                Would you like me to help you find alternatives or check for similar medicines?
                """
            
            # Add AI response to messages
            state["messages"].append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_response = f"I apologize, but I encountered an error while checking the medicine availability. Please try again or contact support."
            state["messages"].append({
                "role": "assistant", 
                "content": error_response
            })
        
        return state
    
    def _check_stock(self, state: AgentState) -> AgentState:
        """Check medicine stock specifically"""
        try:
            medicine_name = state["current_medicine"]
            
            # Search for medicine (case-insensitive)
            medicines = Medicine.objects.filter(
                name__icontains=medicine_name,
                is_active=True
            )
            
            if not medicines.exists():
                # Try searching by generic name
                medicines = Medicine.objects.filter(
                    generic_name__icontains=medicine_name,
                    is_active=True
                )
            
            if medicines.exists():
                medicine = medicines.first()
                state["medicine_found"] = medicine
                
                # Provide detailed stock information
                stock_status = "✅ In Stock" if medicine.available_quantity > 0 else "❌ Out of Stock"
                
                response = f"""
                📊 Stock Information for {medicine.name}
                
                {stock_status}
                • Available Quantity: {medicine.available_quantity} {medicine.unit}
                • Price per {medicine.unit}: ₹{medicine.price_per_unit}
                • Status: {'Active' if medicine.is_active else 'Inactive'}
                
                💊 Additional Details:
                • Generic Name: {medicine.generic_name or 'N/A'}
                • Manufacturer: {medicine.manufacturer or 'N/A'}
                • Category: {medicine.category or 'N/A'}
                • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}
                
                {'Would you like to order this medicine?' if medicine.available_quantity > 0 else 'This medicine is currently out of stock. Would you like to be notified when it\'s back in stock?'}
                """
            else:
                # Medicine not found
                response = f"""
                ❌ Medicine '{medicine_name}' not found in our inventory.
                
                Here are some suggestions:
                • Please check the spelling of the medicine name
                • Try searching with the generic name
                • Ask me about similar medicines in the same category
                
                Would you like me to help you find alternatives or search for similar medicines?
                """
            
            # Add AI response to messages
            state["messages"].append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_response = f"I apologize, but I encountered an error while checking the medicine stock. Please try again or contact support."
            state["messages"].append({
                "role": "assistant", 
                "content": error_response
            })
        
        return state
    
    def _medicine_info(self, state: AgentState) -> AgentState:
        """Provide detailed medicine information"""
        try:
            medicine_name = state["current_medicine"]
            
            # Search for medicine (case-insensitive)
            medicines = Medicine.objects.filter(
                name__icontains=medicine_name,
                is_active=True
            )
            
            if not medicines.exists():
                # Try searching by generic name
                medicines = Medicine.objects.filter(
                    generic_name__icontains=medicine_name,
                    is_active=True
                )
            
            if medicines.exists():
                medicine = medicines.first()
                state["medicine_found"] = medicine
                
                # Provide comprehensive medicine information
                response = f"""
                💊 Medicine Information: {medicine.name}
                
                📋 Basic Details:
                • Generic Name: {medicine.generic_name or 'N/A'}
                • Manufacturer: {medicine.manufacturer or 'N/A'}
                • Category: {medicine.category or 'N/A'}
                • Unit: {medicine.unit}
                
                💰 Pricing & Availability:
                • Price per {medicine.unit}: ₹{medicine.price_per_unit}
                • Available Quantity: {medicine.available_quantity} {medicine.unit}
                • Stock Status: {'✅ In Stock' if medicine.available_quantity > 0 else '❌ Out of Stock'}
                
                📝 Additional Information:
                • Description: {medicine.description or 'No description available'}
                • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}
                • Status: {'Active' if medicine.is_active else 'Inactive'}
                • Last Updated: {medicine.updated_at.strftime('%B %d, %Y at %I:%M %p')}
                
                {'Would you like to order this medicine?' if medicine.available_quantity > 0 else 'This medicine is currently out of stock.'}
                """
            else:
                # Medicine not found
                response = f"""
                ❌ Medicine '{medicine_name}' not found in our inventory.
                
                Here are some suggestions:
                • Please check the spelling of the medicine name
                • Try searching with the generic name
                • Ask me about similar medicines in the same category
                
                Would you like me to help you find alternatives or search for similar medicines?
                """
            
            # Add AI response to messages
            state["messages"].append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_response = f"I apologize, but I encountered an error while retrieving medicine information. Please try again or contact support."
            state["messages"].append({
                "role": "assistant", 
                "content": error_response
            })
        
        return state
    
    def _place_order(self, state: AgentState) -> AgentState:
        """Place the order and create database entries"""
        try:
            # If medicine_found is not set, try to find it from conversation history
            if not state["medicine_found"]:
                # Look for medicine in conversation history by analyzing previous AI responses
                medicine_name = None
                quantity = None
                
                # Search through conversation history for order details
                for msg in reversed(state["messages"]):
                    if msg.get("role") == "assistant":
                        content = msg.get("content", "")
                        # Look for order details in AI responses
                        if "Order Details:" in content and "Medicine:" in content:
                            # Extract medicine name from the order details
                            import re
                            medicine_match = re.search(r'Medicine:\s*([^\n•]+)', content)
                            if medicine_match:
                                medicine_name = medicine_match.group(1).strip()
                            
                            # Extract quantity from the order details
                            quantity_match = re.search(r'Quantity:\s*(\d+)', content)
                            if quantity_match:
                                quantity = int(quantity_match.group(1))
                            break
                
                # If not found in AI responses, try to extract from user messages
                if not medicine_name:
                    for msg in reversed(state["messages"]):
                        if msg.get("role") == "user":
                            message_lower = msg.get("content", "").lower()
                            # Look for medicine names in user messages
                            medicine_names = ['azithromycin', 'paracetamol', 'aspirin', 'ibuprofen', 'amoxicillin', 'metformin', 'omeprazole']
                            for med in medicine_names:
                                if med in message_lower:
                                    medicine_name = med
                                    break
                            if medicine_name:
                                break
                
                if medicine_name:
                    # Search for the medicine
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
                        state["medicine_found"] = medicines.first()
                        if quantity:
                            state["requested_quantity"] = quantity
                    else:
                        response = f"I'm sorry, but I couldn't find '{medicine_name}' in our inventory. Please check the medicine name and try again."
                        state["messages"].append({"role": "assistant", "content": response})
                        return state
                else:
                    response = "I'm sorry, but I don't have the medicine details to place the order. Please start over with a new medicine request."
                    state["messages"].append({"role": "assistant", "content": response})
                    return state
            
            medicine = state["medicine_found"]
            quantity = state["requested_quantity"] or 1
            
            # Enhanced validation
            if quantity <= 0:
                response = "Please specify a valid quantity greater than 0."
                state["messages"].append({"role": "assistant", "content": response})
                return state
            
            if quantity > 100:  # Reasonable limit
                response = "For orders larger than 100 units, please contact our support team directly for bulk pricing and availability."
                state["messages"].append({"role": "assistant", "content": response})
                return state
            
            # Check availability again before placing order
            if medicine.available_quantity < quantity:
                response = f"""
                ⚠️ Insufficient Stock Available
                
                You requested: {quantity} {medicine.unit}
                Available: {medicine.available_quantity} {medicine.unit}
                
                Would you like to:
                1. Order the available quantity ({medicine.available_quantity} {medicine.unit})
                2. Wait for restocking
                3. Look for alternatives
                
                Please let me know your preference.
                """
                state["messages"].append({"role": "assistant", "content": response})
                return state
            
            # Note: We'll proceed with the order even if prescription is required
            # The prescription can be handled during checkout/verification
            
            # Calculate total cost
            total_cost = medicine.price_per_unit * quantity
            
            # Create order with enhanced details
            order = Order.objects.create(
                user_id=state["user_id"],
                status='pending',  # Start as pending for better flow
                total_amount=total_cost,
                estimated_delivery=datetime.now().date() + timedelta(days=3),
                notes=f"Order placed via medical chatbot for {medicine.name}"
            )
            
            # Create order item
            OrderItem.objects.create(
                order=order,
                medicine=medicine,
                quantity=quantity,
                unit_price=medicine.price_per_unit,
                total_price=total_cost
            )
            
            # Update medicine quantity
            medicine.available_quantity -= quantity
            medicine.save()
            
            # Update order status to confirmed after successful inventory update
            order.status = 'confirmed'
            order.save()
            
            state["order_created"] = order
            
            # Generate enhanced response
            prescription_note = ""
            if medicine.prescription_required:
                prescription_note = f"""
            
            📋 Important: Prescription Required
            • This medicine requires a valid prescription
            • Please have your prescription ready for verification
            • Our team will contact you for prescription verification before processing
            """
            
            response = f"""
            🎉 Order Placed Successfully!
            
            📋 Order Summary:
            • Order ID: {order.short_order_id}
            • Medicine: {medicine.name}
            • Generic Name: {medicine.generic_name or 'N/A'}
            • Quantity: {quantity} {medicine.unit}
            • Unit Price: ₹{medicine.price_per_unit}
            • Total Amount: ₹{total_cost}
            • Status: {order.status.title()}
            
            📅 Delivery Information:
            • Estimated Delivery: {order.estimated_delivery.strftime('%B %d, %Y')} (3 working days)
            • Order Date: {order.created_at.strftime('%B %d, %Y at %I:%M %p')}
            
            📞 Next Steps:
            • You will receive a confirmation email shortly
            • Our team will process your order within 24 hours
            • You can track your order using Order ID: {order.short_order_id}
            • Keep your order ID for reference: {order.short_order_id}
            
            💊 Medicine Details:
            • Manufacturer: {medicine.manufacturer or 'N/A'}
            • Category: {medicine.category or 'N/A'}
            • Prescription Required: {'Yes' if medicine.prescription_required else 'No'}{prescription_note}
            
            Thank you for choosing our pharmacy! Is there anything else I can help you with?
            """
            
            state["messages"].append({"role": "assistant", "content": response})
            
        except Exception as e:
            error_response = f"""
            ❌ Order Placement Failed
            
            I apologize, but there was an error placing your order. This could be due to:
            • Inventory changes since your last check
            • System temporary unavailability
            • Network connectivity issues
            
            Please try again in a few moments, or contact our support team for assistance.
            
            Error details: {str(e)}
            """
            state["messages"].append({"role": "assistant", "content": error_response})
        
        return state
    
    def _order_info(self, state: AgentState) -> AgentState:
        """Handle order information queries based on user role"""
        try:
            user_id = state["user_id"]
            
            # Get user object to check if they are admin/staff
            try:
                user = User.objects.get(id=user_id)
                is_admin = user.is_staff or user.is_superuser
            except User.DoesNotExist:
                response = "I apologize, but I couldn't retrieve your user information. Please try again."
                state["messages"].append({"role": "assistant", "content": response})
                return state
            
            # Get the last user message to determine specific query
            last_message = ""
            for msg in reversed(state["messages"]):
                if msg.get("role") == "user":
                    last_message = msg.get("content", "").lower()
                    break
            
            # Extract order ID if mentioned
            order_id_match = re.search(r'([a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})|([a-f0-9]{8})', last_message)
            specific_order_id = order_id_match.group(0) if order_id_match else None
            
            if specific_order_id:
                # Query specific order
                if is_admin:
                    # Admin can view any order
                    orders = Order.objects.filter(
                        order_id__startswith=specific_order_id[:8]
                    ).select_related('user').prefetch_related('items__medicine')
                else:
                    # Regular user can only view their own orders
                    orders = Order.objects.filter(
                        user=user,
                        order_id__startswith=specific_order_id[:8]
                    ).select_related('user').prefetch_related('items__medicine')
                
                if orders.exists():
                    order = orders.first()
                    order_items = order.items.all()
                    
                    # Build order details
                    items_text = []
                    for item in order_items:
                        items_text.append(f"• {item.medicine.name} - {item.quantity} {item.medicine.unit} - ₹{item.total_price}")
                    
                    items_list = "\n".join(items_text)
                    
                    admin_info = ""
                    if is_admin:
                        admin_info = f"\n👤 Customer: {order.user.first_name} {order.user.last_name} ({order.user.email})"
                    
                    response = f"""
                    📋 Order Details - ID: {order.short_order_id}
                    
                    📊 Order Information:
                    • Status: {order.status.title()}
                    • Total Amount: ₹{order.total_amount}
                    • Order Date: {order.created_at.strftime('%B %d, %Y at %I:%M %p')}
                    • Last Updated: {order.updated_at.strftime('%B %d, %Y at %I:%M %p')}
                    • Estimated Delivery: {order.estimated_delivery.strftime('%B %d, %Y') if order.estimated_delivery else 'Not set'}
                    {admin_info}
                    
                    💊 Ordered Items:
                    {items_list}
                    
                    📝 Additional Information:
                    • Delivery Address: {order.delivery_address if order.delivery_address else 'Not provided'}
                    • Notes: {order.notes if order.notes else 'None'}
                    
                    Need to track another order or need help with anything else?
                    """
                else:
                    response = f"❌ Order with ID '{specific_order_id}' not found or you don't have permission to view it."
                
            else:
                # Show order history/summary
                if is_admin:
                    # Admin can view all orders
                    recent_orders = Order.objects.all().select_related('user').prefetch_related('items__medicine').order_by('-created_at')[:10]
                    total_orders = Order.objects.count()
                    pending_orders = Order.objects.filter(status='pending').count()
                    confirmed_orders = Order.objects.filter(status='confirmed').count()
                    
                    if recent_orders.exists():
                        order_list = []
                        for order in recent_orders:
                            items_count = order.items.count()
                            order_list.append(
                                f"• {order.short_order_id} - {order.user.email} - ₹{order.total_amount} - {order.status.title()} ({items_count} items)"
                            )
                        
                        orders_text = "\n".join(order_list)
                        
                        response = f"""
                        👑 Admin Order Dashboard
                        
                        📊 Quick Stats:
                        • Total Orders: {total_orders}
                        • Pending Orders: {pending_orders}
                        • Confirmed Orders: {confirmed_orders}
                        
                        📋 Recent Orders (Last 10):
                        {orders_text}
                        
                        💡 Admin Commands:
                        • View specific order: "Show order [ORDER_ID]"
                        • Filter by status: "Show pending orders"
                        • Filter by user: "Show orders for [email]"
                        
                        What would you like to check next?
                        """
                    else:
                        response = "📊 No orders found in the system."
                        
                else:
                    # Regular user can only view their own orders
                    user_orders = Order.objects.filter(user=user).select_related('user').prefetch_related('items__medicine').order_by('-created_at')
                    
                    if user_orders.exists():
                        # Get recent orders (last 5)
                        recent_orders = user_orders[:5]
                        
                        order_list = []
                        for order in recent_orders:
                            items_count = order.items.count()
                            status_emoji = {
                                'pending': '⏳',
                                'confirmed': '✅',
                                'processing': '🔄',
                                'shipped': '🚚',
                                'delivered': '📦',
                                'cancelled': '❌'
                            }.get(order.status, '📋')
                            
                            order_list.append(
                                f"• {status_emoji} {order.short_order_id} - ₹{order.total_amount} - {order.status.title()} ({items_count} items) - {order.created_at.strftime('%b %d, %Y')}"
                            )
                        
                        orders_text = "\n".join(order_list)
                        
                        # Get order statistics
                        total_user_orders = user_orders.count()
                        total_spent = sum(order.total_amount for order in user_orders)
                        pending_count = user_orders.filter(status='pending').count()
                        delivered_count = user_orders.filter(status='delivered').count()
                        
                        response = f"""
                        📋 Your Order History
                        
                        📊 Your Stats:
                        • Total Orders: {total_user_orders}
                        • Total Spent: ₹{total_spent}
                        • Pending: {pending_count}
                        • Delivered: {delivered_count}
                        
                        🕐 Recent Orders:
                        {orders_text}
                        
                        💡 You can:
                        • Track specific order: "Track order [ORDER_ID]"
                        • View order details: "Show order [ORDER_ID]"
                        • Check order status: "Status of order [ORDER_ID]"
                        
                        {"" if total_user_orders <= 5 else f"Showing latest 5 orders. You have {total_user_orders} total orders."}
                        
                        Need help with any specific order?
                        """
                    else:
                        response = """
                        📋 No Order History Found
                        
                        It looks like you haven't placed any orders yet.
                        
                        💊 Ready to place your first order?
                        • Browse our medicines: "Show available medicines"
                        • Search for specific medicine: "Check [medicine name]"
                        • Order medicine: "I want to buy [medicine name]"
                        
                        How can I help you get started?
                        """
            
            # Add AI response to messages
            state["messages"].append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_response = f"""
            ❌ Error Retrieving Order Information
            
            I apologize, but I encountered an error while retrieving your order information. This could be due to:
            • Database connectivity issues
            • Temporary system unavailability
            • Permission-related problems
            
            Please try again in a few moments, or contact our support team for assistance.
            
            Error details: {str(e)}
            """
            state["messages"].append({
                "role": "assistant", 
                "content": error_response
            })
        
        return state
    
    def _general_chat(self, state: AgentState) -> AgentState:
        """Handle general medicine-related conversations"""
        # Get the last user message from the conversation
        last_message = ""
        for msg in reversed(state["messages"]):
            if msg.get("role") == "user":
                last_message = msg.get("content", "")
                break
        
        # Check if user is asking about categories, manufacturers, or bulk search
        if any(keyword in last_message.lower() for keyword in ['category', 'categories', 'type', 'types']):
            return self._handle_category_query(state)
        elif any(keyword in last_message.lower() for keyword in ['manufacturer', 'brand', 'company']):
            return self._handle_manufacturer_query(state)
        elif any(keyword in last_message.lower() for keyword in ['list', 'show', 'all medicines', 'available']):
            return self._handle_bulk_search(state)
        else:
            # Create a medical assistant prompt
            medical_prompt = f"""
            You are a helpful medical pharmacy assistant. The user is asking: "{last_message}"
            
            Provide helpful information about:
            - Medicine information and details
            - General health advice (but always recommend consulting a doctor)
            - Pharmacy services
            - Ordering process
            - Stock availability
            - Medicine categories and manufacturers
            - Order tracking and management
            
            Be friendly, professional, and always remind users to consult healthcare professionals for medical advice.
            Keep responses concise but informative.
            """
            
            try:
                response = llm.invoke(medical_prompt)
                state["messages"].append({
                    "role": "assistant",
                    "content": response.content
                })
            except Exception as e:
                fallback_response = "I'm here to help with your medical and pharmacy needs. How can I assist you today?"
                state["messages"].append({
                    "role": "assistant",
                    "content": fallback_response
                })
        
        return state
    
    def _handle_category_query(self, state: AgentState) -> AgentState:
        """Handle queries about medicine categories"""
        try:
            categories = Medicine.objects.filter(
                is_active=True,
                category__isnull=False
            ).values_list('category', flat=True).distinct().order_by('category')
            
            if categories:
                category_list = "\n".join([f"• {cat}" for cat in categories])
                response = f"""
                📋 Available Medicine Categories:
                
                {category_list}
                
                You can ask me about:
                • Medicines in a specific category
                • Stock availability by category
                • Popular medicines in each category
                
                Just tell me which category interests you!
                """
            else:
                response = "I don't have category information available at the moment. Please try asking about specific medicines."
            
            state["messages"].append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_response = "I apologize, but I couldn't retrieve the category information. Please try again."
            state["messages"].append({
                "role": "assistant",
                "content": error_response
            })
        
        return state
    
    def _handle_manufacturer_query(self, state: AgentState) -> AgentState:
        """Handle queries about medicine manufacturers"""
        try:
            manufacturers = Medicine.objects.filter(
                is_active=True,
                manufacturer__isnull=False
            ).values_list('manufacturer', flat=True).distinct().order_by('manufacturer')
            
            if manufacturers:
                manufacturer_list = "\n".join([f"• {mfg}" for mfg in manufacturers])
                response = f"""
                🏭 Available Medicine Manufacturers:
                
                {manufacturer_list}
                
                You can ask me about:
                • Medicines from a specific manufacturer
                • Stock availability by manufacturer
                • Popular medicines from each manufacturer
                
                Just tell me which manufacturer interests you!
                """
            else:
                response = "I don't have manufacturer information available at the moment. Please try asking about specific medicines."
            
            state["messages"].append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_response = "I apologize, but I couldn't retrieve the manufacturer information. Please try again."
            state["messages"].append({
                "role": "assistant",
                "content": error_response
            })
        
        return state
    
    def _handle_bulk_search(self, state: AgentState) -> AgentState:
        """Handle bulk medicine search queries"""
        try:
            # Get some sample medicines
            medicines = Medicine.objects.filter(is_active=True)[:10]
            
            if medicines:
                medicine_list = []
                for med in medicines:
                    stock_status = "✅ In Stock" if med.available_quantity > 0 else "❌ Out of Stock"
                    medicine_list.append(f"• {med.name} - ₹{med.price_per_unit} - {stock_status}")
                
                medicine_text = "\n".join(medicine_list)
                response = f"""
                💊 Sample of Available Medicines:
                
                {medicine_text}
                
                📊 Quick Stats:
                • Total Active Medicines: {Medicine.objects.filter(is_active=True).count()}
                • In Stock: {Medicine.objects.filter(is_active=True, available_quantity__gt=0).count()}
                • Out of Stock: {Medicine.objects.filter(is_active=True, available_quantity=0).count()}
                
                You can:
                • Ask about specific medicines
                • Search by category or manufacturer
                • Check stock availability
                • Get detailed medicine information
                • View your order history
                
                What would you like to know more about?
                """
            else:
                response = "I don't have any medicines in the database at the moment. Please contact support."
            
            state["messages"].append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_response = "I apologize, but I couldn't retrieve the medicine information. Please try again."
            state["messages"].append({
                "role": "assistant",
                "content": error_response
            })
        
        return state
    
    def process_message(self, user_id: int, message: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """Process a user message and return the response"""
        if conversation_history is None:
            conversation_history = []
        
        # Add the current message to conversation history
        conversation_history.append({
            "role": "user",
            "content": message
        })
        
        # Create initial state with conversation history
        initial_state: AgentState = {
            "messages": conversation_history,
            "user_id": user_id,
            "current_medicine": None,
            "requested_quantity": None,
            "medicine_found": None,
            "order_created": None,
            "conversation_context": "",
            "query_type": None,
            "next_action": "analyze"
        }
        
        # Run the graph
        try:
            final_state = self.graph.invoke(initial_state)
            
            # Handle both dict and object state formats
            if hasattr(final_state, 'messages'):
                messages = final_state.messages
                order_created = final_state.order_created
            else:
                messages = final_state["messages"]
                order_created = final_state["order_created"]
            
            return {
                "success": True,
                "response": messages[-1]["content"],
                "conversation_history": messages,
                "order_created": order_created.short_order_id if order_created else None
            }
        except Exception as e:
            return {
                "success": False,
                "response": "I apologize, but I encountered an error. Please try again.",
                "conversation_history": conversation_history,
                "error": str(e)
            }


# Create a global instance
medical_agent = MedicalAgent()