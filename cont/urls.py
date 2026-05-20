from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('contact/add/', views.contact_add_view, name='contact_add'),
    path('contact/list/', views.contact_list_view, name='contact_list'),
    path('change-password/', views.change_password_view, name='change_password'),
]
