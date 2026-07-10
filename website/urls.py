
from django.urls import path
from . import views
from django.urls import path
from .views import admin_dashboard, create_task_api
from .views import create_client_api, create_note_api



urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('dashboard/', admin_dashboard, name='admin_dashboard'),
    path('dashboard/tasks/create/', create_task_api, name='create_task_api'),
    path('dashboard/clients/create/', create_client_api, name='create_client_api'),
    path('dashboard/notes/create/', create_note_api, name='create_note_api'),
    path('dashboard/tasks/update-stage/', views.update_task_stage, name='update_task_stage'),
    
    

    
]





