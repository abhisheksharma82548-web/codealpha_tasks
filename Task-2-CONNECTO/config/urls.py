from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('social.urls')),
    path('circles/', include('connect_circles.urls')),
]
