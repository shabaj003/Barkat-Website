from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('categories/', views.categories, name='categories'),
    path('price-range/', views.price_range, name='price_range'),
    path('<slug:slug>/', views.product_detail, name='product_detail'),
    path('<int:product_id>/review/', views.add_review, name='add_review'),
    path('<int:product_id>/my-review/', views.get_user_review, name='get_user_review'),
]
