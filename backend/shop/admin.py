from django.contrib import admin
from .models import User, Category, Product, Review, CartItem, Order, Sale


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'email')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'parent', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'limited_edition', 'sort_index')
    list_filter = ('category', 'limited_edition')
    search_fields = ('name', 'description')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('product__name', 'user__username')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'quantity', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('user__username', 'product__name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_price', 'delivery_method', 'payment_method', 'is_paid', 'created_at')
    list_filter = ('delivery_method', 'payment_method', 'is_paid', 'created_at')
    search_fields = ('user__username', 'user__email')



@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "product", "discount_percent", "is_active", "start_date", "end_date")
    list_filter = ("is_active", "start_date", "end_date")
    search_fields = ("title", "description", "product__name")