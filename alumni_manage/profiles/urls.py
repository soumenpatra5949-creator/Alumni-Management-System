from django.urls import path

from . import views


urlpatterns = [
    path('', views.edit_profile, name='profile_edit'),
    path('edit/', views.edit_profile),
]
