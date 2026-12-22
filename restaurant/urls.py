
from django.urls import path
from .views import (MenuAPIView, OrderListCreateAPIView, OrderStatusUpdateAPIView,
    ReservationCreateAPIView)

urlpatterns = [
    path('menu/', MenuAPIView.as_view(), name='menu-api'),
    path('orders/', OrderListCreateAPIView.as_view(), name='orders-api'),
    path(
        'orders/<int:pk>/status/',
        OrderStatusUpdateAPIView.as_view(),
        name='order-status-update'
    ),

    path(
        'reservations/',
        ReservationCreateAPIView.as_view(),
        name='reservation-create'
    ),
]
