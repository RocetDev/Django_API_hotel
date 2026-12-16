from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models

from .choices import ROOM_TYPE, STATUS, BOOKING_STATUS


class TimeStampedModel(models.Model):
    created_time = models.DateTimeField(auto_now_add=True, verbose_name="Время создания")
    updated_time = models.DateTimeField(auto_now=True, verbose_name="Время обновления")

    class Meta:
        abstract = True


class User(TimeStampedModel, AbstractUser):

    middle_name = models.CharField(max_length=100, null=True, blank=True, verbose_name="Отчество")
    age = models.PositiveIntegerField(null=True, blank=True, verbose_name="Возраст")
    bio = models.CharField(max_length=500, null=True, blank=True, verbose_name="Био")

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return self.get_full_name() or self.username


class Room(TimeStampedModel):
    class Meta:
        verbose_name = "Комната"
        verbose_name_plural = "Комнаты"
        ordering = ["-created_time", "price"]
        indexes = [
            models.Index(fields=["price", "hotel_rating"]),
            models.Index(fields=["price"]),
            models.Index(fields=["hotel_rating"]),
        ]

    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    room_type = models.CharField(max_length=20, choices=ROOM_TYPE, verbose_name="Тип номера")
    location = models.CharField(max_length=200, verbose_name="Локация")
    hotel = models.CharField(max_length=100, verbose_name="Отель")
    hotel_rating = models.IntegerField(null=True, blank=True, verbose_name="Оценка отеля")

    beds_count = models.PositiveIntegerField(verbose_name="Кол-во кроватей")
    safebox = models.BooleanField(default=False, verbose_name="Наличие сейфа")
    status = models.CharField(max_length=20, choices=STATUS, verbose_name="Статус")
    description = models.CharField(max_length=1000, null=True, blank=True, verbose_name="Описание")


class Booking(TimeStampedModel):
    class Meta:
        verbose_name = "Бронь"
        verbose_name_plural = "Брони"
        ordering = ["-created_time"]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings",
        verbose_name="Пользователь",
    )
    room = models.ForeignKey(
        Room, on_delete=models.CASCADE, related_name="bookings", verbose_name="Комната",
    )

    check_in = models.DateField(verbose_name="Дата заезда")
    check_out = models.DateField(verbose_name="Дата выезда")
    final_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Финальная стоимость")
    status = models.CharField(
        max_length=20, choices=BOOKING_STATUS, default="pending_payment", verbose_name="Статус",
    )

    def __str__(self):
        return f"Бронь #{self.pk} ({self.user} -> {self.room})"
