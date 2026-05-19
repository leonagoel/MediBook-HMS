from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('book/<int:slot_id>/', views.book_slot, name='book_slot'),
    path('my/', views.my_bookings, name='my_bookings'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
]
