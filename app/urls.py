from django.urls import path
from . import views

urlpatterns = [
    path('', views.add_airport, name='add_airport'),
    path('nth-node/', views.find_nth_node, name='nth_node'),
    path('longest/', views.longest_node, name='longest_node'),
    path('shortest/', views.shortest_between_two, name='shortest_between_two'),
]
