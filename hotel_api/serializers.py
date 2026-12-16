from datetime import date

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Room, Booking, User


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "id", "username", "password",
            "first_name", "last_name", "middle_name",
            "age", "bio",
            "is_staff",
            "created_time", "updated_time",
        ]
        read_only_fields = ["id", "created_time", "updated_time"]

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

    def validate_password(self, value):
        if value:
            validate_password(value)
        return value


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True, required=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ["username", "password", "first_name", "last_name", "middle_name", "age", "bio"]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = [
            "id", "price", "room_type", "location", "hotel", "hotel_rating",
            "beds_count", "safebox", "status", "description",
            "created_time", "updated_time",
        ]
        read_only_fields = ["id", "created_time", "updated_time"]

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Цена должна быть положительной.")
        return value


class BookingSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())
    user_detail = UserSerializer(source="user", read_only=True)
    room_detail = RoomSerializer(source="room", read_only=True)
    nights = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            "id", "user", "user_detail", "room", "room_detail",
            "check_in", "check_out", "nights", "final_price", "status",
            "created_time", "updated_time",
        ]
        read_only_fields = ["id", "final_price", "created_time", "updated_time"]

    def create(self, validated_data):
        validated_data['status'] = "pending_payment"
        return super().create(validated_data)

    def get_nights(self, obj) -> int:
        return (obj.check_out - obj.check_in).days

    def validate(self, attrs):
        check_in = attrs.get("check_in", getattr(self.instance, "check_in", None))
        check_out = attrs.get("check_out", getattr(self.instance, "check_out", None))
        room = attrs.get("room", getattr(self.instance, "room", None))

        if check_in and check_out and check_out <= check_in:
            raise serializers.ValidationError("Дата выезда должна быть позже даты заезда.")
        if check_in and check_in < date.today():
            raise serializers.ValidationError("Дата заезда не может быть в прошлом.")

        if room and check_in and check_out:
            if room.status != "available":
                raise serializers.ValidationError("Номер недоступен для бронирования.")
            # пересечение с активными бронями того же номера
            overlap = Booking.objects.filter(
                room=room, status__in=["pending_payment", "confirmed"],
                check_in__lt=check_out, check_out__gt=check_in,
            ).exclude(pk=getattr(self.instance, "pk", None))
            if overlap.exists():
                raise serializers.ValidationError("Номер уже забронирован на эти даты.")

            attrs["final_price"] = room.price * (check_out - check_in).days
        return attrs
