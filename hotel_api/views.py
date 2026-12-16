from django.contrib.auth import get_user_model
from rest_framework import viewsets, permissions, generics, status
from rest_framework.response import Response

from .models import Room, Booking
from .serializers import UserSerializer, RegisterSerializer, RoomSerializer, BookingSerializer
from .permissions import IsOwnerOrAdmin
from rest_framework.permissions import IsAdminUser

User = get_user_model()

'''
физический смысл систем массового обслужевания 
- выбор оптимальной стратегии
- это вероятность застать значение p(g) в любой момент времени
'''


class RegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя (доступна без токена)."""
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    """Данные текущего пользователя: посмотреть и заполнить свои данные."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserViewSet(viewsets.ModelViewSet):
    """CRUD пользователей (админ видит всех, обычный юзер — только себя)."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]

    # def get_queryset(self):
    #     if self.request.user.is_staff:
    #         return User.objects.all()
    #     return User.objects.filter(pk=self.request.user.pk)


class RoomViewSet(viewsets.ModelViewSet):
    """CRUD номеров: список, детально, создание, редактирование, удаление."""
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    # permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsAdminUser()]


class BookingViewSet(viewsets.ModelViewSet):
    """Брони: юзер видит/меняет свои, админ — все."""

    serializer_class = BookingSerializer
    # permission_classes = [permissions.IsAuthenticated]
    queryset = Booking.objects.select_related("user", "room")

    def get_queryset(self):
        qs = self.queryset
        if self.request.user.is_staff:
            return qs
        return qs.filter(user=self.request.user)

    def perform_destroy(self, instance):
        # отмена брони: не удаляем запись, а ставим статус "Отменена"
        instance.status = "cancelled"
        instance.save()

    def get_permissions(self):
        if self.action in ("update", "partial_update"):
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]