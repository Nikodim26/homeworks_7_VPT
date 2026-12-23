from django.db import transaction
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from users.models import Payment, User
from users.premissions import CanRegisterOrAdmin, IsAdminUserOnly
from users.serializers import UserSerializer, PaymentSerializer
from users.services import create_stripe_price, create_stripe_session, create_stripe_product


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

        with transaction.atomic():
            payment = serializer.save(user=self.request.user)

            target = payment.paid_lesson or payment.paid_course
            product = create_stripe_product(str(target) if target else "Платеж по счету")
            price = create_stripe_price(payment.amount, product.id)
            session_id, payment_link = create_stripe_session(price)

            payment.session_id = session_id
            payment.link = payment_link
            payment.save()
