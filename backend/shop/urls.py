from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet, ProductViewSet, ReviewViewSet,
    CartItemViewSet, OrderViewSet, RegisterView, LogoutView,
    SaleViewSet, BannerViewSet, TagViewSet,CatalogViewSet
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenVerifyView

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'basket', CartItemViewSet, basename='basket')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'sales', SaleViewSet, basename='sale')
router.register(r'banners', BannerViewSet, basename='banner')
router.register(r'tags', TagViewSet, basename='tag')
router.register(r'catalog', ProductViewSet, basename='catalog')

urlpatterns = [
    # Стандартные DRF маршруты
    path('', include(router.urls)),

    path('basket', CartItemViewSet.as_view({'get': 'list'}), name='basket-no-slash'),
    path('categories', CategoryViewSet.as_view({'get': 'list'}), name='categories-no-slash'),
    path('products/limited', ProductViewSet.as_view({'get': 'limited'}), name='products-limited-no-slash'),
    path('products/popular', ProductViewSet.as_view({'get': 'popular'}), name='products-popular-no-slash'),
    path('sale', SaleViewSet.as_view({'get': 'list'}), name='sale-no-slash'),
    path('tags', TagViewSet.as_view({'get': 'list'}), name='tags-no-slash'),

    # JWT
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # Авторизация
    path('sign-out/', LogoutView.as_view(), name='sign-out'),
    path('register/', RegisterView.as_view(), name='register'),
]
