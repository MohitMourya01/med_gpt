# Medical Chatbot Project

A full-stack medical chatbot application with Django backend and React frontend.

## Project Structure

```
Medical Chatbot/
├── backend/                 # Django Backend
│   ├── accounts/           # User authentication app
│   ├── chat/              # Chat functionality app
│   ├── medical_chatbot/   # Django project settings
│   ├── manage.py          # Django management script
│   ├── requirements.txt   # Python dependencies
│   ├── db.sqlite3         # SQLite database
│   └── medicine_list.xlsx # Medicine data
├── frontend/              # React Frontend
│   ├── public/            # Static assets
│   ├── src/               # React source code
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   ├── types/         # TypeScript type definitions
│   │   └── utils/         # Utility functions
│   ├── package.json       # Node.js dependencies
│   └── tsconfig.json      # TypeScript configuration
└── README.md              # This file
```

## Backend Setup (Django)

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Run migrations:
   ```bash
   python manage.py migrate
   ```

6. Start the development server:
   ```bash
   python manage.py runserver
   ```

The backend will be available at `http://localhost:8000`

## Frontend Setup (React)

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

The frontend will be available at `http://localhost:3000`

## Features

- User authentication and registration
- Medical chatbot with AI-powered responses
- Medicine database integration
- Responsive web interface
- JWT-based authentication
- CORS-enabled for cross-origin requests

## Technology Stack

### Backend
- Django 4.2.7
- Django REST Framework
- JWT Authentication
- SQLite Database
- CORS Headers

### Frontend
- React 18.2.0
- TypeScript
- Tailwind CSS
- Axios for API calls
- React Router for navigation

## Development

Both frontend and backend can be run simultaneously for full-stack development. Make sure to start the backend server first, then the frontend server.