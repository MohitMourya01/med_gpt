import React from 'react';
import MedicalChat from '../components/MedicalChat';
import { Order } from '../types';

const ChatPage: React.FC = () => {
  const handleOrderCreated = (order: Order) => {
    console.log('Order created:', order);
    // You can add additional logic here, like showing a success message
    // or redirecting to an orders page
  };

  return <MedicalChat onOrderCreated={handleOrderCreated} />;
};

export default ChatPage;