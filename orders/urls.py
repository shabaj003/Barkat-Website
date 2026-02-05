from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_orders, name='get_orders'),
    path('<int:order_id>/', views.order_detail, name='order_detail'),
    path('create/', views.create_order, name='create_order'),
    path('<int:order_id>/status/', views.update_order_status, name='update_order_status'),
]
