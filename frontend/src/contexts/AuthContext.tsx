import React, { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../services/api';

interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
}

interface AuthContextType {
  user: User | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, firstName: string, lastName: string) => Promise<void>;
  logout: () => void;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      // Verify token and get user info
      api.get('/auth/user/')
        .then(response => {
          setUser(response.data);
        })
        .catch(() => {
          localStorage.removeItem('token');
        })
        .finally(() => {
          setLoading(false);
        });
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (email: string, password: string) => {
    const response = await api.post('/auth/login/', { email, password });
    const { tokens } = response.data;
    const { access, refresh } = tokens;
    
    localStorage.setItem('token', access);
    localStorage.setItem('refresh_token', refresh);
    
    const userResponse = await api.get('/auth/user/');
    setUser(userResponse.data);
  };

  const register = async (email: string, password: string, firstName: string, lastName: string) => {
    const response = await api.post('/auth/register/', {
      email,
      password,
      first_name: firstName,
      last_name: lastName
    });
    
    // Auto-login after successful registration
    const { tokens } = response.data;
    const { access, refresh } = tokens;
    
    localStorage.setItem('token', access);
    localStorage.setItem('refresh_token', refresh);
    
    const userResponse = await api.get('/auth/user/');
    setUser(userResponse.data);
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('refresh_token');
    setUser(null);
  };

  const value = {
    user,
    login,
    register,
    logout,
    loading
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
