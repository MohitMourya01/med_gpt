from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('register/', views.signup, name='register'),  # Alias for frontend compatibility
    path('login/', views.login, name='login'),
    path('user/', views.get_user, name='get_user'),
    path('refresh/', views.refresh_token, name='refresh_token'),
]
