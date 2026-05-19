from django.urls import path
from . import views

app_name = 'availability'

urlpatterns = [
    path('manage/', views.manage_slots, name='manage_slots'),
    path('create/', views.create_slot, name='create_slot'),
    path('delete/<int:slot_id>/', views.delete_slot, name='delete_slot'),
    path('doctors/', views.browse_doctors, name='browse_doctors'),
    path('doctor/<int:doctor_id>/slots/', views.doctor_slots_public, name='doctor_slots'),
]
