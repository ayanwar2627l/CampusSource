from django.urls import path
from . import views

urlpatterns = [
    path('book/<int:resource_id>/', views.book_resource, name='book_resource'),
    path('my/', views.my_bookings, name='my_bookings'),
    path('<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('all/', views.all_bookings, name='all_bookings'),
    path('<int:pk>/<str:status>/', views.update_booking_status, name='update_booking_status'),
]
