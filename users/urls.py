from django.urls import path
from .views import (
    register_view, login_view, logout_view,
    dashboard_view, profile_view, profile_update_view,
    password_change_view, purchase_history_view,
    account_settings_view
)

urlpatterns = [
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    
    # Profile URLs
    path('profile/', profile_view, name='profile'),
    path('profile/edit/', profile_update_view, name='profile_edit'),
    path('profile/password/', password_change_view, name='password_change'),
    path('profile/purchases/', purchase_history_view, name='purchase_history'),
    path('profile/settings/', account_settings_view, name='account_settings'),
]