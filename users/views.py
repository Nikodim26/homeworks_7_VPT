from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from users.models import Payment, User
from users.premissions import CanRegisterOrAdmin, IsAdminUserOnly
from users.serializers import UserSerializer, PaymentSerializer


class UsersViewSet(ModelViewSet):
    serializer_class = UserSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return User.objects.all()

        return User.objects.filter(pk=user.pk)

    def get_permissions(self):
        if self.action == 'create':
            return [CanRegisterOrAdmin()]
        return [IsAuthenticated()]


class PaymentsViewSet(ModelViewSet):
    serializer_class = PaymentSerializer

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Payment.objects.none()
        if user.is_superuser:
            return Payment.objects.all()
        return Payment.objects.filter(user=user)

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdminUserOnly()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)