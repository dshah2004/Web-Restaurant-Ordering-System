from decimal import Decimal
from datetime import datetime

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import MenuItem, Order, OrderItem, Reservation
from .serializers import (
    MenuItemSerializer,
    OrderSerializer,
    CreateOrderSerializer,
    ReservationSerializer
)


# ==================================
# MENU API
# ==================================

class MenuAPIView(APIView):

    def get(self, request):

        # Show only available menu items
        menu_items = MenuItem.objects.filter(is_available=True)

        # Search menu items by name
        search = request.query_params.get('search')

        if search:
            menu_items = menu_items.filter(
                name__icontains=search
            )

        serializer = MenuItemSerializer(
            menu_items,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


# ==================================
# ORDER LIST AND CREATE API
# ==================================

class OrderListCreateAPIView(APIView):

    def get(self, request):

        orders = Order.objects.prefetch_related(
            'items__menu_item'
        ).all().order_by('-created_at')

        # Filter orders by status
        order_status = request.query_params.get('status')

        if order_status:

            valid_statuses = [
                choice[0]
                for choice in Order.STATUS_CHOICES
            ]

            order_status = order_status.upper()

            if order_status not in valid_statuses:
                return Response(
                    {"error": "Invalid order status."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            orders = orders.filter(
                status=order_status
            )

        serializer = OrderSerializer(
            orders,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def post(self, request):

        # Validate incoming order data
        input_serializer = CreateOrderSerializer(
            data=request.data
        )

        if not input_serializer.is_valid():
            return Response(
                input_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        validated_data = input_serializer.validated_data

        with transaction.atomic():

            total_amount = Decimal('0.00')
            order_items = []

            # Create order
            order = Order.objects.create(
                customer_name=validated_data['customer_name'],
                customer_email=validated_data['customer_email'],
                total_amount=Decimal('0.00'),
                status='PENDING'
            )

            for item in validated_data['items']:

                # Use the already-validated MenuItem object
                menu_item = item['menu_item']

                quantity = item['quantity']

                # Calculate price using database value
                item_total = menu_item.price * quantity
                total_amount += item_total

                order_items.append(
                    OrderItem(
                        order=order,
                        menu_item=menu_item,
                        quantity=quantity,
                        price=menu_item.price
                    )
                )

            # Save all order items together
            OrderItem.objects.bulk_create(order_items)

            # Update final order total
            order.total_amount = total_amount

            order.save(
                update_fields=['total_amount']
            )

        # Fetch complete order details
        order = Order.objects.prefetch_related(
            'items__menu_item'
        ).get(id=order.id)

        serializer = OrderSerializer(order)

        return Response(
            {
                "message": "Order created successfully!",
                "order": serializer.data
            },
            status=status.HTTP_201_CREATED
        )


# ==================================
# UPDATE ORDER STATUS API
# ==================================

class OrderStatusUpdateAPIView(APIView):

    def patch(self, request, pk):

        try:
            order = Order.objects.get(pk=pk)

        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        new_status = request.data.get(
            'status', ''
        ).upper()

        valid_statuses = [
            choice[0]
            for choice in Order.STATUS_CHOICES
        ]

        if new_status not in valid_statuses:
            return Response(
                {
                    "error": "Invalid status.",
                    "valid_statuses": valid_statuses
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Completed and cancelled orders cannot return to pending
        if (
            order.status in ['COMPLETED', 'CANCELLED']
            and new_status == 'PENDING'
        ):
            return Response(
                {
                    "error": (
                        "Completed or cancelled orders "
                        "cannot return to pending."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = new_status

        order.save(
            update_fields=['status']
        )

        serializer = OrderSerializer(order)

        return Response(
            {
                "message": "Order status updated successfully!",
                "order": serializer.data
            },
            status=status.HTTP_200_OK
        )


# ==================================
# CREATE RESERVATION API
# ==================================

class ReservationCreateAPIView(APIView):

    def post(self, request):

        serializer = ReservationSerializer(
            data=request.data
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        reservation_date = serializer.validated_data[
            'reservation_date'
        ]

        reservation_time = serializer.validated_data[
            'reservation_time'
        ]

        guest_count = serializer.validated_data[
            'guest_count'
        ]

        # Do not allow reservations in the past
        reservation_datetime = datetime.combine(
            reservation_date,
            reservation_time
        )

        if timezone.is_naive(reservation_datetime):
            reservation_datetime = timezone.make_aware(
                reservation_datetime,
                timezone.get_current_timezone()
            )

        if reservation_datetime <= timezone.now():
            return Response(
                {
                    "error": (
                        "Reservation date and time "
                        "must be in the future."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check reservation capacity
        with transaction.atomic():

            existing_guests = Reservation.objects.filter(
                reservation_date=reservation_date,
                reservation_time=reservation_time
            ).exclude(
                status='CANCELLED'
            ).aggregate(
                total_guests=Sum('guest_count')
            )['total_guests'] or 0

            if existing_guests + guest_count > 20:
                return Response(
                    {
                        "error": "Reservation capacity exceeded.",
                        "maximum_capacity": 20,
                        "already_reserved": existing_guests,
                        "available_seats": 20 - existing_guests
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            reservation = serializer.save()

        return Response(
            {
                "message": "Reservation created successfully!",
                "reservation": ReservationSerializer(
                    reservation
                ).data
            },
            status=status.HTTP_201_CREATED
        )
