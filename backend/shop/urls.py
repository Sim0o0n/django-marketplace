from django.urls import path
from .views import (
    banners, categories, catalog, products_popular, products_limited,
    sales, basket, orders, sign_in, sign_up, sign_out, product,
    product_reviews, tags, profile, profile_password, avatar,
    order, payment
)

urlpatterns = [
    path('banners/', banners),
    path('categories/', categories),
    path('catalog/', catalog),
    path('products/popular/', products_popular),
    path('products/limited/', products_limited),
    path('sales/', sales),
    path('basket/', basket),
    path('basket', basket),
    path('orders/', orders),
    path('sign-in/', sign_in),
    path('sign-up/', sign_up),
    path('sign-out/', sign_out),
    path('product/<int:id>/', product),
    path('product/<int:id>/reviews/', product_reviews),
    path('tags/', tags),
    path('profile/', profile),
    path('profile/password/', profile_password),
    path('profile/avatar/', avatar),
    path('order/<int:id>/', order),
    path('payment/<int:id>/', payment),
]