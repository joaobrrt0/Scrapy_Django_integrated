from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('products/', views.pegue_todos_produtos, name='pegue_todos_produtos'),
]