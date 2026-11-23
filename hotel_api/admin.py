from django.contrib import admin

from .models import Room, Booking


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("id", "hotel", "room_type", "price", "status", "beds_count")
    list_filter = ("status", "room_type")
    search_fields = ("hotel", "location")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "room", "check_in", "check_out", "final_price", "status")
    list_filter = ("status",)
    search_fields = ("user__username", "room__hotel")
