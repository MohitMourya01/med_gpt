export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
}

export interface Message {
  message: string;
  message_type: 'user' | 'ai';
  created_at: string;
}

export interface Conversation {
  conversation_id: string;
  created_at: string;
  updated_at: string;
  title?: string;
}

export interface Medicine {
  id: number;
  name: string;
  generic_name: string;
  description: string;
  price_per_unit: string;
  available_quantity: number;
  unit: string;
  category: string;
  manufacturer: string;
  prescription_required: boolean;
  is_active: boolean;
}

export interface OrderItem {
  medicine: Medicine;
  quantity: number;
  unit_price: string;
  total_price: string;
}

export interface Order {
  order_id: string;
  short_order_id: string;
  status: string;
  total_amount: string;
  delivery_address: string;
  notes: string;
  created_at: string;
  updated_at: string;
  estimated_delivery: string;
  items: OrderItem[];
}

export interface AuthResponse {
  access: string;
  refresh: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
}

export interface MedicalChatRequest {
  message: string;
  conversation_id: string;
}

export interface MedicalChatResponse {
  message: string;
  user_message: Message;
  ai_response: Message;
  conversation_history: Message[];
  order_created?: boolean;
  order_id?: string;
}
