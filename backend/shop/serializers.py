from rest_framework import serializers
from .models import (Category, Product, Review,
                     CartItem, Order, User, Sale, Banner,Tag)

# ---------- Пользователи ----------
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'phone', 'avatar']
        extra_kwargs = {'role': {'read_only': True}}

    def create(self, validated_data):
        validated_data['role'] = 'customer'
        user = User(
            username=validated_data['username'],
            email=validated_data['email'],
            phone=validated_data.get('phone'),
            avatar=validated_data.get('avatar')
        )
        user.set_password(validated_data['password'])
        user.save()
        return user

# ---------- Категории ----------
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'parent', 'is_active']

# ---------- Товары ----------
class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category', write_only=True
    )
    images = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'category', 'category_id',
                  'limited_edition', 'sort_index', 'images']

    def get_images(self, obj):
        if getattr(obj, 'image', None):
            return [{'src': obj.image.url, 'alt': obj.name}]
        return [{'src': '/static/frontend/assets/img/default-product.png', 'alt': 'no image'}]

# ---------- Отзывы ----------
class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'product', 'user', 'rating', 'text', 'created_at']

# ---------- Корзина ----------
class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )

    class Meta:
        model = CartItem
        fields = ['id', 'user', 'product', 'product_id', 'quantity', 'added_at']
        extra_kwargs = {'user': {'read_only': True}}

# ---------- Заказы ----------
class OrderSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True, source='cartitem_set')

    class Meta:
        model = Order
        fields = ['id', 'user', 'items', 'total_price', 'delivery_method',
                  'payment_method', 'is_paid', 'created_at']
        extra_kwargs = {'user': {'read_only': True}}

# ---------- Распродажи ----------
class SaleSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()

    class Meta:
        model = Sale
        fields = ['id', 'title', 'description', 'discount_percent',
                  'start_date', 'end_date', 'is_active', 'product']

    def get_product(self, obj):
        if obj.product:
            return ProductSerializer(obj.product).data
        # Дефолтный продукт если пусто
        return {
            'id': None,
            'name': 'No product',
            'description': '',
            'price': '0.00',
            'limited_edition': False,
            'sort_index': 0,
            'images': [{'src': '/static/frontend/assets/img/default-product.png', 'alt': 'no image'}],
            'category': {'id': None, 'name': 'No category', 'parent': None, 'is_active': False}
        }

# ---------- Баннеры ----------
class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ['id', 'title', 'image', 'link', 'is_active']

# ---------- Тэги ----------
class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']