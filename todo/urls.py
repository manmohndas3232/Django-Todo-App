from django.urls import path
from . import views

from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

app_name = 'todo'

urlpatterns = [
    path('',views.task_list,name='task_list'),
    path('add/',views.task_create,name='task_create'),
    path('edit/<int:pk>/',views.task_update,name='task_update'),
    path('delete/<int:pk>/',views.task_delete,name='task_delete'),
    path('toggle/<int:pk>/',views.task_toggle_complete,name='task_toggle_complete'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),

    path('login/', views.user_login, name='login'),

    path('logout/', views.user_logout, name='logout'),

    path('change-password/', views.change_password, name='change_password'),

]
