from rest_framework import viewsets, generics, filters, serializers, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Sum, Q
from django.db.models.functions import Coalesce
import uuid

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.views import APIView

from .models import Category, Product, Review, CartItem, Order, User, Sale, Banner, Tag
from .serializers import (
    CategorySerializer, ProductSerializer, ReviewSerializer,
    CartItemSerializer, OrderSerializer, UserSerializer,
    SaleSerializer, BannerSerializer, TagSerializer)
from .permissions import IsAdmin, IsCustomer, ReadOnly


# ---------- Пустой сериализатор ----------
class EmptySerializer(serializers.Serializer):
    pass


# ---------- Категории ----------
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            return [IsAdmin()]
        return [ReadOnly()]


# ---------- Товары ----------
class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ['price', 'created_at', 'review_count', 'purchases_count']
    ordering = ['-created_at']
    search_fields = ['name', 'description']

    def get_permissions(self):
        if self.request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            return [IsAdmin()]
        return [ReadOnly()]

    def get_queryset(self):
        qs = Product.objects.all().annotate(
            review_count=Count('reviews', distinct=True),
            purchases_count=Coalesce(Sum('cartitem__quantity'), 0)
        )

        min_price = self.request.query_params.get('filter[minPrice]')
        max_price = self.request.query_params.get('filter[maxPrice]')
        name = self.request.query_params.get('filter[name]')
        category = self.request.query_params.get('filter[category]')
        limited = self.request.query_params.get('filter[limited_edition]')
        available = self.request.query_params.get('filter[available]')

        if min_price:
            qs = qs.filter(price__gte=min_price)
        if max_price:
            qs = qs.filter(price__lte=max_price)
        if name:
            qs = qs.filter(name__icontains=name)
        if category:
            qs = qs.filter(category_id=category)
        if limited:
            qs = qs.filter(limited_edition=limited.lower() in ['true', '1'])
        if available:
            qs = qs.filter(is_active=available.lower() in ['true', '1'])

        return qs

    @action(detail=False, methods=['get'])
    def popular(self, request):
        qs = Product.objects.annotate(
            purchases_count=Coalesce(Sum('cartitem__quantity'), 0)
        ).filter(purchases_count__gt=0).order_by('-purchases_count')
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def limited(self, request):
        qs = Product.objects.filter(limited_edition=True).order_by('-created_at')
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)



# ---------- Отзывы ----------
class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            if not self.request.user.is_authenticated or self.request.user.role != "customer":
                raise PermissionDenied("Только авторизованные покупатели могут оставлять отзывы")
            return [IsCustomer()]
        return [ReadOnly()]


# ---------- Корзина ----------
class CartItemViewSet(viewsets.ModelViewSet):
    serializer_class = CartItemSerializer
    lookup_field = 'id'

    def get_queryset(self):
        user = self.request.user
        cart_token = self.request.query_params.get('cart_token')
        if user.is_authenticated:
            return CartItem.objects.filter(user=user)
        elif cart_token:
            return CartItem.objects.filter(cart_token=cart_token)
        return CartItem.objects.none()

    def list(self, request, *args, **kwargs):
        """Возвращаем массив вместо объекта"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def perform_create(self, serializer):
        """Добавляем в корзину"""
        user = self.request.user
        cart_token = self.request.data.get('cart_token')
        if user.is_authenticated:
            serializer.save(user=user)
        elif cart_token:
            serializer.save(cart_token=cart_token)
        else:
            serializer.save(cart_token=str(uuid.uuid4()))

    def destroy(self, request, *args, **kwargs):
        """Удаляем или уменьшаем количество"""
        data = request.data
        item_id = data.get('id')
        count = data.get('count', 1)
        try:
            item = CartItem.objects.get(id=item_id)
            if item.quantity > count:
                item.quantity -= count
                item.save()
            else:
                item.delete()
        except CartItem.DoesNotExist:
            pass

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)



# ---------- Заказы ----------
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == 'customer':
            return Order.objects.filter(user=user)
        elif user.is_authenticated and user.role == 'admin':
            return Order.objects.all()
        return Order.objects.none()

    def get_permissions(self):
        user = self.request.user
        if not user.is_authenticated:
            return [ReadOnly()]
        elif user.role == "admin":
            return [IsAdmin()]
        elif user.role == "customer":
            return [IsCustomer()]
        return []

    def perform_create(self, serializer):
        if not self.request.user.is_authenticated or self.request.user.role != 'customer':
            raise PermissionDenied("Для оформления заказа нужно зарегистрироваться")
        serializer.save(user=self.request.user)


# ---------- Регистрация ----------
class RegisterView(generics.CreateAPIView):
    serializer_class = UserSerializer
    queryset = User.objects.all()

    def perform_create(self, serializer):
        user = serializer.save()
        cart_token = self.request.data.get('cart_token')
        if cart_token:
            CartItem.objects.filter(cart_token=cart_token).update(user=user, cart_token=None)


# ---------- Логаут ----------
class LogoutView(APIView):
    serializer_class = EmptySerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return Response({"detail": "Refresh token required"}, status=status.HTTP_400_BAD_REQUEST)
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({"detail": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)


# ---------- Распродажи ----------
class SaleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SaleSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = {
        'product': ['exact'],
        'discount_percent': ['gte', 'lte'],
        'is_active': ['exact'],
        'start_date': ['gte', 'lte'],
        'end_date': ['gte', 'lte'],
    }
    ordering_fields = ['start_date', 'end_date', 'discount_percent']
    ordering = ['-start_date']
    search_fields = ['title', 'description']

    def get_queryset(self):
        return Sale.objects.filter(is_active=True)


# ---------- Баннеры ----------
class BannerViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BannerSerializer

    def get_queryset(self):
        return Banner.objects.filter(is_active=True)


# ---------- Прочие вспомогательные viewsets ----------
class PopularProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.annotate(
            purchases_count=Coalesce(Sum('cartitem__quantity'), 0)
        ).filter(purchases_count__gt=0).order_by('-purchases_count')


class LimitedProductViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(limited_edition=True).order_by('-created_at')

# ---------- Тэги ----------

class TagViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TagSerializer
    pagination_class = None

    def get_queryset(self):
        return Tag.objects.filter(is_deleted=False)


# ---------- Каталог ----------
class CatalogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter, filters.SearchFilter]
    filterset_fields = {
        'category': ['exact'],
        'price': ['gte', 'lte'],
        'limited_edition': ['exact'],
        'is_active': ['exact'],
    }
    ordering_fields = ['price', 'created_at', 'review_count', 'purchases_count']
    ordering = ['-created_at']
    search_fields = ['name', 'description']

    def get_queryset(self):
        qs = Product.objects.filter(is_deleted=False, is_active=True).annotate(
            review_count=Count('reviews', distinct=True),
            purchases_count=Coalesce(Sum('cartitem__quantity'), 0)
        )

        params = self.request.query_params

        name = params.get('filter[name]')
        min_price = params.get('filter[minPrice]')
        max_price = params.get('filter[maxPrice]')
        available = params.get('filter[available]')
        limited = params.get('filter[limited]')

        if name:
            qs = qs.filter(name__icontains=name)
        if min_price:
            qs = qs.filter(price__gte=min_price)
        if max_price:
            qs = qs.filter(price__lte=max_price)
        if available == 'true':
            qs = qs.filter(is_active=True)
        if limited == 'true':
            qs = qs.filter(limited_edition=True)

        return qs
