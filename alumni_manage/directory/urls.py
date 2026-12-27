from django.urls import path

from . import views


urlpatterns = [
    path('', views.search_alumni, name='directory_search'),
    path('<int:pk>/', views.alumni_detail, name='alumni_detail'),
]
