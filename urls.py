# today/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('add/', views.add_weight, name='add_weight'),
    path('edit/<int:pk>/', views.edit_weight, name='edit_weight'),
    path('delete/<int:pk>/', views.delete_weight, name='delete_weight'),
    path('weight_loss/', views.weight_loss, name='weight_loss'),
]
