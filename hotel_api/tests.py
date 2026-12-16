"""
Smoke-тесты API: регистрация, JWT, CRUD, пагинация, права доступа, Swagger.
Запуск: uv run python manage.py test hotel_api --settings=hotel_backend.settings_test
"""
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Room, Booking


class ApiSmokeTests(APITestCase):
    def setUp(self):
        register_url = reverse("register")
        resp = self.client.post(register_url, {
            "username": "ivan", "password": "Str0ngPass!123",
            "first_name": "Иван", "last_name": "Иванов", "age": 25,
        }, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)

        token_resp = self.client.post(reverse("token_obtain_pair"), {
            "username": "ivan", "password": "Str0ngPass!123",
        }, format="json")
        self.assertEqual(token_resp.status_code, status.HTTP_200_OK, token_resp.data)
        self.access = token_resp.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

        self.room = Room.objects.create(
            price=5000, room_type="Classic", location="Москва, ул. Ленина 1",
            hotel="Отель Альфа", hotel_rating=4, beds_count=2,
            safebox=True, status="available", description="Хороший номер",
        )

    def test_me(self):
        resp = self.client.get(reverse("me"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data["username"], "ivan")

    def test_room_crud(self):
        # list (пагинация)
        resp = self.client.get(reverse("room-list"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("results", resp.data)  # признак пагинации
        self.assertEqual(resp.data["count"], 1)

        # create
        resp = self.client.post(reverse("room-list"), {
            "price": "8000.00", "room_type": "VIP", "location": "Сочи, набережная",
            "hotel": "Отель Бета", "hotel_rating": 5, "beds_count": 3,
            "safebox": False, "status": "available", "description": "",
        }, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)
        room_id = resp.data["id"]

        # retrieve / update / delete
        self.assertEqual(self.client.get(f"/api/rooms/{room_id}/").status_code, 200)
        self.assertEqual(self.client.patch(f"/api/rooms/{room_id}/", {"price": "9000.00"}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/rooms/{room_id}/").status_code, 204)

    def test_booking_flow(self):
        resp = self.client.post(reverse("booking-list"), {
            "room": self.room.id, "check_in": "2030-01-10", "check_out": "2030-01-15",
        }, format="json")
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.data)
        self.assertEqual(resp.data["status"], "pending_payment")
        self.assertEqual(resp.data["nights"], 5)
        self.assertEqual(resp.data["final_price"], "25000.00")  # 5000 * 5 ночей

        booking_id = resp.data["id"]

        # список броней только свои
        resp = self.client.get(reverse("booking-list"))
        self.assertEqual(resp.data["count"], 1)

        # пересекающаяся бронь запрещена
        resp = self.client.post(reverse("booking-list"), {
            "room": self.room.id, "check_in": "2030-01-12", "check_out": "2030-01-14",
        }, format="json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

        # отмена брони (DELETE -> status=cancelled)
        resp = self.client.delete(f"/api/bookings/{booking_id}/")
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Booking.objects.get(pk=booking_id).status, "cancelled")

    def test_unauthenticated_denied(self):
        self.client.credentials()
        resp = self.client.get(reverse("room-list"))
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_jwt_refresh(self):
        refresh = self.client.post(reverse("token_obtain_pair"), {
            "username": "ivan", "password": "Str0ngPass!123",
        }, format="json").data["refresh"]
        resp = self.client.post(reverse("token_refresh"), {"refresh": refresh}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("access", resp.data)

    def test_swagger_schema(self):
        resp = self.client.get(reverse("schema"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("jwtAuth", resp.text)  # схема с JWT-безопасностью для Authorize
