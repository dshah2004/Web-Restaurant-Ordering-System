
from rest_framework import serializers
from .models import MenuItem, Order, OrderItem, Reservation


# ==================================
# MENU SERIALIZER
# ==================================

class MenuItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = MenuItem
        fields = [
            'id',
            'name',
            'price',
            'is_available',
            'image_url'
        ]


# ==================================
# ORDER ITEM SERIALIZER (OUTPUT)
# ==================================

class OrderItemSerializer(serializers.ModelSerializer):

    menu_item = MenuItemSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'menu_item',
            'quantity',
            'price'
        ]


# ==================================
# ORDER SERIALIZER (OUTPUT)
# ==================================

class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'customer_name',
            'customer_email',
            'items',
            'total_amount',
            'status',
            'created_at'
        ]


# ==================================
# ORDER ITEM INPUT VALIDATION
# ==================================

class OrderItemInputSerializer(serializers.Serializer):

    menu_item_id = serializers.PrimaryKeyRelatedField(
        queryset=MenuItem.objects.all(),
        source='menu_item'
    )

    quantity = serializers.IntegerField(min_value=1)


# ==================================
# CREATE ORDER SERIALIZER
# ==================================

class CreateOrderSerializer(serializers.Serializer):

    customer_name = serializers.CharField(max_length=150)
    customer_email = serializers.EmailField()
    items = OrderItemInputSerializer(many=True)

    def validate_items(self, items):

        if not items:
            raise serializers.ValidationError(
                "An order must contain at least one item."
            )

        # Get already-validated MenuItem objects
        menu_items = [
            item['menu_item']
            for item in items
        ]

        # Prevent duplicate menu items
        item_ids = [
            menu_item.id
            for menu_item in menu_items
        ]

        if len(item_ids) != len(set(item_ids)):
            raise serializers.ValidationError(
                "Duplicate menu items are not allowed."
            )

        # Check availability without another database query
        unavailable = [
            menu_item.name
            for menu_item in menu_items
            if not menu_item.is_available
        ]

        if unavailable:
            raise serializers.ValidationError(
                f"Unavailable items: {', '.join(unavailable)}"
            )

        return items


# ==================================
# RESERVATION SERIALIZER
# ==================================

class ReservationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Reservation
        fields = [
            'id',
            'customer_name',
            'reservation_date',
            'reservation_time',
            'guest_count',
            'created_at'
        ]

        read_only_fields = [
            'id',
            'created_at'
        ]

    def validate_guest_count(self, value):

        if value < 1:
            raise serializers.ValidationError(
                "At least one guest is required."
            )

        return value
