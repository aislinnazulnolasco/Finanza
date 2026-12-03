"""Solo se publica el panel administrativo propio; no existe bypass de Django-admin."""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
]
