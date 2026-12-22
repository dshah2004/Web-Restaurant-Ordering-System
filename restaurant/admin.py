from django.contrib import admin

# Register your models here.
from .models import MenuItem, Order, OrderItem, Reservation


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'is_available')
    list_filter = ('is_available',)
    search_fields = ('name',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer_name',
        'customer_email',
        'total_amount',
        'status',
        'created_at'
    )
    list_filter = ('status', 'created_at')
    search_fields = ('customer_name', 'customer_email')
    inlines = [OrderItemInline]


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer_name',
        'reservation_date',
        'reservation_time',
        'guest_count',
        'status'
    )
    list_filter = ('status','reservation_date',)
    search_fields = ('customer_name',)