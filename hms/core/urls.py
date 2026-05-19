from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('availability/', include('apps.availability.urls')),
    path('bookings/', include('apps.bookings.urls')),
    path('calendar/', include('apps.calendar_integration.urls')),
    path('dashboard/', include('apps.accounts.dashboard_urls')),
    path('', RedirectView.as_view(url='/accounts/login/', permanent=False)),
]
