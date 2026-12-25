from django.urls import path

from . import views


urlpatterns = [
    path('', views.search_alumni, name='directory_search'),
]
