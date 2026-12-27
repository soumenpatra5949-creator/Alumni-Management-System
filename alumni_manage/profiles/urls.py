from django.urls import path
from . import views

urlpatterns = [
    path('', views.view_profile, name='profile_view'),
    path('edit/', views.edit_profile, name='profile_edit'),
]
