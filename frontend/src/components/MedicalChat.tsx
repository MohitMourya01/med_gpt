import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { api } from '../services/api';
import { Message, Conversation, MedicalChatRequest, MedicalChatResponse, Order } from '../types';
import VoiceInput from './VoiceInput';
import VoiceOutput from './VoiceOutput';
import VoiceSettings from './VoiceSettings';

interface MedicalChatProps {
  onOrderCreated?: (order: Order) => void;
}

// 1. Define the greeting message as a constant outside the component
const GREETING_MESSAGE: Message = {
  message: "Welcome! I'm your Medical Pharmacy Assistant. You can ask me to purchase medicine, search for drug information, check availability, or track your order. What can I assist you with?",
  message_type: 'ai',
  created_at: new Date().toISOString(),
};

const MedicalChat: React.FC<MedicalChatProps> = ({ onOrderCreated }) => {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [showPurchaseButton, setShowPurchaseButton] = useState(false);
  const [purchaseMessage, setPurchaseMessage] = useState('');
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const [showVoiceSettings, setShowVoiceSettings] = useState(false);
  const [clearVoiceTrigger, setClearVoiceTrigger] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    loadConversations();
  }, []);

  const loadConversations = async () => {
    try {
      const response = await api.get('/chat/conversations/');
      const loadedConversations = response.data.conversations;
      setConversations(loadedConversations);
      // 3. (Enhancement) If the user has no chats, create one automatically
      if (loadedConversations.length === 0) {
        createNewChat();
      }
    } catch (error) {
      console.error('Error loading conversations:', error);
    }
  };

  const createNewChat = async () => {
    try {
      const response = await api.post('/chat/new-chat/', {});
      const newConversation = response.data.conversation;
      setConversations(prev => [newConversation, ...prev]);
      setCurrentConversationId(newConversation.conversation_id);
      // 2. Instead of an empty array, set the messages to our greeting
      setMessages([GREETING_MESSAGE]);
      setShowPurchaseButton(false);
    } catch (error) {
      console.error('Error creating new chat:', error);
    }
  };

  const loadConversationMessages = async (conversationId: string) => {
    try {
      const response = await api.get(`/chat/conversations/${conversationId}/messages/`);
      setMessages(response.data.messages);
      setCurrentConversationId(conversationId);
      setShowPurchaseButton(false);
    } catch (error) {
      console.error('Error loading messages:', error);
    }
  };

  const sendMedicalMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMessage.trim() || loading || !currentConversationId) return;

    const messageToSend = inputMessage.trim();
    
    const userMessage: Message = {
      message: messageToSend,
      message_type: 'user',
      created_at: new Date().toISOString()
    };
    
    // If the only message is the greeting, replace it. Otherwise, add to it.
    const newMessages = messages.length === 1 && messages[0] === GREETING_MESSAGE
        ? [userMessage]
        : [...messages, userMessage];

    setMessages(newMessages);
    setInputMessage('');
    setClearVoiceTrigger(prev => !prev);
    setLoading(true);
    setShowPurchaseButton(false);

    if (messages.length === 0 || (messages.length === 1 && messages[0] === GREETING_MESSAGE)) {
      const title = generateConversationTitle(messageToSend);
      setConversations(prev => 
        prev.map(conv => 
          conv.conversation_id === currentConversationId 
            ? { ...conv, title }
            : conv
        )
      );
    }

    try {
      const response = await api.post<MedicalChatResponse>('/chat/medical-chat/', {
        message: messageToSend,
        conversation_id: currentConversationId
      });

      const aiMessage: Message = {
        message: response.data.ai_response.message,
        message_type: 'ai',
        created_at: response.data.ai_response.created_at
      };

      setMessages(prev => [...prev, aiMessage]);
      
      if (messageToSend.toLowerCase().includes('buy') || 
          messageToSend.toLowerCase().includes('purchase') || 
          messageToSend.toLowerCase().includes('order')) {
        setShowPurchaseButton(true);
        setPurchaseMessage(messageToSend);
      }

      if (response.data.order_created && onOrderCreated) {
        console.log('Order created:', response.data.order_id);
      }
      
      loadConversations();
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: Message = {
        message: 'Sorry, I encountered an error. Please try again.',
        message_type: 'ai',
        created_at: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handlePurchaseMedicine = async () => {
    if (!currentConversationId) return;

    setLoading(true);
    try {
      const response = await api.post<MedicalChatResponse>('/chat/medical-chat/', {
        message: purchaseMessage,
        conversation_id: currentConversationId
      });

      const aiMessage: Message = {
        message: response.data.ai_response.message,
        message_type: 'ai',
        created_at: response.data.ai_response.created_at
      };

      setMessages(prev => [...prev, aiMessage]);
      setShowPurchaseButton(false);

      if (response.data.order_created && onOrderCreated) {
        console.log('Order created:', response.data.order_id);
        setTimeout(() => {
          navigate('/orders');
        }, 2000);
      }
    } catch (error) {
      console.error('Error processing purchase:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 1) return 'Today';
    if (diffDays === 2) return 'Yesterday';
    if (diffDays <= 7) return `${diffDays - 1} days ago`;
    return date.toLocaleDateString();
  };

  const generateConversationTitle = (firstMessage: string) => {
    return firstMessage.length > 30 ? firstMessage.substring(0, 30) + '...' : firstMessage;
  };

  const getConversationTitle = (conversation: Conversation) => {
    if (conversation.title) return conversation.title;
    return `Chat ${conversation.conversation_id.slice(0, 8)}`;
  };

  const deleteConversation = (conversationId: string) => {
    setConversations(prev => prev.filter(conv => conv.conversation_id !== conversationId));
    if (currentConversationId === conversationId) {
      setCurrentConversationId(null);
      setMessages([]);
      setShowPurchaseButton(false);
    }
  };

  const handleVoiceTranscript = (transcript: string) => {
    if (!loading) {
      setInputMessage(transcript);
      setVoiceError(null);
    }
  };

  const handleVoiceError = (error: string) => {
    setVoiceError(error);
    console.error('Voice input error:', error);
  };

  return (
    <div className="h-screen flex bg-gray-900 text-white">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-64' : 'w-0'} transition-all duration-300 bg-gray-800 border-r border-gray-700 flex flex-col overflow-hidden`}>
        <div className="p-4 border-b border-gray-700">
          <button
            onClick={createNewChat}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition duration-200 flex items-center justify-center space-x-2"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            <span>New Medical Chat</span>
          </button>
        </div>
        
        <div className="flex-1 overflow-y-auto p-2">
          <div className="space-y-1">
            {conversations.map((conversation) => (
              <div
                key={conversation.conversation_id}
                className={`group flex items-center p-3 rounded-lg transition duration-200 ${
                  currentConversationId === conversation.conversation_id
                    ? 'bg-gray-700'
                    : 'hover:bg-gray-700'
                }`}
              >
                <button
                  onClick={() => loadConversationMessages(conversation.conversation_id)}
                  className="flex-1 text-left min-w-0"
                >
                  <div className="text-sm text-gray-300 truncate">
                    {getConversationTitle(conversation)}
                  </div>
                  <div className="text-xs text-gray-500">
                    {formatDate(conversation.updated_at)}
                  </div>
                </button>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    deleteConversation(conversation.conversation_id);
                  }}
                  className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-600 rounded transition duration-200"
                >
                  <svg className="w-4 h-4 text-gray-400 hover:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </div>
            ))}
          </div>
        </div>
        
        <div className="p-4 border-t border-gray-700">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center">
              <span className="text-sm font-medium">
                {user?.first_name?.charAt(0) || 'U'}
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium text-white truncate">
                {user?.first_name} {user?.last_name}
              </div>
              <div className="text-xs text-gray-400 truncate">
                {user?.email}
              </div>
            </div>
          </div>
          <button
            onClick={logout}
            className="w-full text-left text-gray-400 hover:text-white px-3 py-2 rounded-lg transition duration-200"
          >
            Logout
          </button>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-gray-800 border-b border-gray-700 p-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 hover:bg-gray-700 rounded-lg transition duration-200"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
            <h1 className="text-xl font-semibold">Medical Pharmacy Assistant</h1>
          </div>
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setShowVoiceSettings(true)}
              className="flex items-center space-x-2 px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition duration-200"
              title="Voice Settings"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
              <span>Voice Settings</span>
            </button>
            <button
              onClick={() => navigate('/orders')}
              className="flex items-center space-x-2 px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition duration-200"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
              </svg>
              <span>Orders</span>
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4">
          <div className="max-w-4xl mx-auto space-y-6">
            {messages.length === 0 && (
              <div className="text-center text-gray-400 mt-20">
                <div className="text-6xl mb-4">💊</div>
                <h3 className="text-2xl font-medium mb-2">Welcome to Medical Pharmacy</h3>
                <p className="text-lg mb-6">Ask me about medicines, place orders, or get medical information.</p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-w-2xl mx-auto">
                  <div className="bg-gray-800 p-4 rounded-lg text-left">
                    <h4 className="text-white font-medium mb-2">💊 Purchase Medicines</h4>
                    <p className="text-sm text-gray-400">Ask to buy specific medicines and quantities</p>
                  </div>
                  <div className="bg-gray-800 p-4 rounded-lg text-left">
                    <h4 className="text-white font-medium mb-2">🔍 Medicine Search</h4>
                    <p className="text-sm text-gray-400">Search for medicines and check availability</p>
                  </div>
                  <div className="bg-gray-800 p-4 rounded-lg text-left">
                    <h4 className="text-white font-medium mb-2">ℹ️ Medicine Info</h4>
                    <p className="text-sm text-gray-400">Get detailed information about medicines</p>
                  </div>
                  <div className="bg-gray-800 p-4 rounded-lg text-left">
                    <h4 className="text-white font-medium mb-2">📋 Order Tracking</h4>
                    <p className="text-sm text-gray-400">Track your orders and delivery status</p>
                  </div>
                </div>
                <p className="text-sm mt-6">Start a new conversation or select an existing one from the sidebar.</p>
              </div>
            )}

            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex ${message.message_type === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className={`max-w-3xl ${message.message_type === 'user' ? 'ml-12' : 'mr-12'}`}>
                  <div className="flex items-start space-x-3">
                    {message.message_type === 'ai' && (
                      <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center flex-shrink-0">
                        <span className="text-sm font-medium">AI</span>
                      </div>
                    )}
                    <div className={`flex-1 ${message.message_type === 'user' ? 'order-2' : 'order-1'}`}>
                      <div className={`p-4 rounded-lg ${
                        message.message_type === 'user'
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-700 text-white'
                      }`}>
                        <div className="flex items-start justify-between">
                          <p className="whitespace-pre-wrap flex-1">{message.message}</p>
                          {message.message_type === 'ai' && (
                            <div className="ml-2 flex-shrink-0">
                              <VoiceOutput
                                text={message.message}
                                autoPlay={index === messages.length - 1 && message.message_type === 'ai'}
                              />
                            </div>
                          )}
                        </div>
                      </div>
                      <div className={`text-xs text-gray-500 mt-1 ${
                        message.message_type === 'user' ? 'text-right' : 'text-left'
                      }`}>
                        {new Date(message.created_at).toLocaleTimeString()}
                      </div>
                    </div>
                    {message.message_type === 'user' && (
                      <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center flex-shrink-0 order-1">
                        <span className="text-sm font-medium">
                          {user?.first_name?.charAt(0) || 'U'}
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex justify-start">
                <div className="max-w-3xl mr-12">
                  <div className="flex items-start space-x-3">
                    <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center flex-shrink-0">
                      <span className="text-sm font-medium">AI</span>
                    </div>
                    <div className="bg-gray-700 text-white p-4 rounded-lg">
                      <div className="flex space-x-1">
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Purchase Button */}
        {showPurchaseButton && (
          <div className="bg-blue-900 border-t border-blue-700 p-4">
            <div className="max-w-4xl mx-auto">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center">
                    <span className="text-sm font-medium">💊</span>
                  </div>
                  <div>
                    <p className="text-white font-medium">Ready to purchase?</p>
                    <p className="text-blue-200 text-sm">Click the button below to proceed with your order</p>
                  </div>
                </div>
                <button
                  onClick={handlePurchaseMedicine}
                  disabled={loading}
                  className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition duration-200 flex items-center space-x-2"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.5 5M7 13l2.5 5m6-5v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
                  </svg>
                  <span>Purchase Medicine</span>
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Input */}
        <div className="bg-gray-800 border-t border-gray-700 p-4">
          <div className="max-w-4xl mx-auto">
            <form onSubmit={sendMedicalMessage} className="flex space-x-4">
              <div className="flex-1 relative">
                <input
                  type="text"
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  placeholder="Ask about medicines, place orders, or get medical info..."
                  className="w-full bg-gray-700 text-white px-4 py-3 pr-12 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent placeholder-gray-400"
                  disabled={loading || !currentConversationId}
                />
                <div className="absolute right-2 top-1/2 transform -translate-y-1/2">
                  <VoiceInput
                    onTranscript={handleVoiceTranscript}
                    onError={handleVoiceError}
                    disabled={loading || !currentConversationId}
                    className="p-2"
                    clearTrigger={clearVoiceTrigger}
                  />
                </div>
              </div>
              <button
                type="submit"
                disabled={loading || !inputMessage.trim() || !currentConversationId}
                className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition duration-200"
              >
                Send
              </button>
            </form>
            
            {voiceError && (
              <div className="mt-2 p-2 bg-red-600 text-white text-sm rounded-lg">
                {voiceError}
              </div>
            )}
            
            {!currentConversationId && (
              <p className="text-sm text-gray-400 mt-2 text-center">
                Please start a new chat to begin messaging
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Voice Settings Modal */}
      <VoiceSettings
        isOpen={showVoiceSettings}
        onClose={() => setShowVoiceSettings(false)}
      />
    </div>
  );
};

export default MedicalChat;