from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, Room, Booking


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

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("id", "username", "first_name", "last_name", "email", "is_staff")
    search_fields = ("username", "last_name")
    list_filter = ("is_staff", "is_active")