from django.urls import path
from . import views

app_name = 'calendar_integration'

urlpatterns = [
    path('connect/', views.google_connect, name='connect'),
    path('oauth2callback/', views.oauth2_callback, name='oauth2callback'),
    path('disconnect/', views.google_disconnect, name='disconnect'),
]
