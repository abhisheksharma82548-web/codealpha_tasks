from django.urls import path
from . import views

urlpatterns = [
    path('', views.circle_list, name='circle_list'),
    path('create/', views.create_circle, name='create_circle'),
    path('join/<int:circle_id>/', views.join_circle, name='join_circle'),
    path('leave/<int:circle_id>/', views.leave_circle, name='leave_circle'),
]