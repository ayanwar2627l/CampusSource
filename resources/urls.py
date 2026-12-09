from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('resources/', views.resource_list, name='resource_list'),
    path('resources/ask/', views.ask_assistant, name='ask_assistant'),
    path('resources/<int:pk>/', views.resource_detail, name='resource_detail'),
    path('resources/manage/', views.manage_resources, name='manage_resources'),
    path('resources/add/', views.add_resource, name='add_resource'),
    path('resources/<int:pk>/edit/', views.edit_resource, name='edit_resource'),
    path('resources/<int:pk>/delete/', views.delete_resource, name='delete_resource'),
    path('resources/<int:pk>/toggle/', views.toggle_availability, name='toggle_availability'),
]
