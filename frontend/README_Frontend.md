# Medical Chatbot Frontend

A modern React TypeScript frontend for the Medical Chatbot application with a beautiful UI and ChatGPT-like interface.

## Features

- 🎨 **Beautiful Landing Page** - Modern, responsive design with medical theme
- 🔐 **Authentication** - Signup and login with JWT token management
- 💬 **ChatGPT-like Interface** - Real-time chat with AI medical assistant
- 📱 **Responsive Design** - Works perfectly on desktop, tablet, and mobile
- 🎯 **Modern UI Components** - Built with Tailwind CSS and Lucide React icons
- 🔄 **Real-time Updates** - Live message updates and conversation management

## Tech Stack

- **React 18** with TypeScript
- **React Router** for navigation
- **Tailwind CSS** for styling
- **Axios** for API calls
- **Lucide React** for icons
- **Context API** for state management

## Project Structure

```
src/
├── components/          # Reusable UI components
│   └── ProtectedRoute.tsx
├── contexts/           # React Context providers
│   └── AuthContext.tsx
├── pages/              # Page components
│   ├── LandingPage.tsx
│   ├── LoginPage.tsx
│   ├── SignupPage.tsx
│   └── ChatPage.tsx
├── services/           # API service layer
│   └── api.ts
├── types/              # TypeScript type definitions
│   └── index.ts
├── utils/              # Utility functions
│   └── auth.ts
├── App.tsx             # Main app component
├── index.tsx           # App entry point
└── index.css           # Global styles
```

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- npm or yarn
- Django backend running on http://127.0.0.1:8000

### Installation

1. Navigate to the frontend directory:
   ```bash
   cd chatbotUI
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

4. Open your browser and visit `http://localhost:3000`

## Usage

### Landing Page
- Beautiful hero section with medical theme
- Feature highlights and benefits
- Call-to-action buttons for signup/login

### Authentication
- **Signup**: Create new account with email, password, and personal details
- **Login**: Sign in with email and password
- **Auto-redirect**: Automatically redirects to chat after successful authentication

### Chat Interface
- **New Chat**: Start a new conversation with the AI
- **Message History**: View and continue previous conversations
- **Real-time Chat**: Send messages and receive AI responses instantly
- **Responsive Design**: Works on all device sizes

## API Integration

The frontend integrates with the Django backend APIs:

- **Authentication APIs**:
  - `POST /api/auth/signup/` - User registration
  - `POST /api/auth/login/` - User login

- **Chat APIs**:
  - `POST /api/chat/new-chat/` - Create new conversation
  - `POST /api/chat/send-message/` - Send message to AI
  - `GET /api/chat/conversations/` - Get user conversations
  - `GET /api/chat/conversations/{id}/messages/` - Get conversation messages

## Features in Detail

### Landing Page
- Modern gradient background
- Feature cards with icons
- Responsive navigation
- Call-to-action sections

### Authentication Forms
- Form validation
- Password visibility toggle
- Error handling
- Loading states

### Chat Interface
- Sidebar with conversation history
- Real-time message updates
- Typing indicators
- Mobile-responsive design
- Message timestamps

## Styling

The application uses Tailwind CSS with custom configuration:
- **Primary Colors**: Blue theme for main actions
- **Medical Colors**: Green theme for medical elements
- **Custom Components**: Reusable button and input styles
- **Responsive Design**: Mobile-first approach

## Development

### Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm run eject` - Eject from Create React App

### Environment Variables

Create a `.env` file in the root directory:

```env
REACT_APP_API_URL=http://127.0.0.1:8000/api
```

## Deployment

1. Build the application:
   ```bash
   npm run build
   ```

2. The `build` folder contains the production-ready files

3. Deploy to your preferred hosting service (Netlify, Vercel, etc.)

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is part of the Medical Chatbot application.

