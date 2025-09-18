from rest_framework import serializers
from .models import User, Category, Product, Review, CartItem, Order, Sale, Banner, Tag

# -------------------- User --------------------
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'phone', 'avatar', 'password']
        extra_kwargs = {'role': {'read_only': True}}

    def create(self, validated_data):
        user = User(
            username=validated_data['username'],
            email=validated_data['email'],
            phone=validated_data.get('phone'),
        )
        user.set_password(validated_data['password'])
        user.save()
        return user

    def get_avatar(self, obj):
        if obj.avatar:
            return {'src': obj.avatar.url, 'alt': obj.username}
        return {'src': '/static/frontend/assets/img/default-avatar.png', 'alt': 'no avatar'}


# -------------------- Category --------------------
class CategorySerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='name')
    image = serializers.SerializerMethodField()
    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'title', 'parent', 'is_active', 'image', 'subcategories']

    def get_image(self, obj):
        if obj.icon:
            return {'src': obj.icon.url, 'alt': obj.name}
        return {'src': '/static/frontend/assets/img/default-category.png', 'alt': 'no image'}

    def get_subcategories(self, obj):
        children = obj.children.all()
        return CategorySerializer(children, many=True).data if children else []


# -------------------- Product --------------------
class ProductSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='name')
    count = serializers.SerializerMethodField()
    freeDelivery = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'title', 'description', 'price', 'count', 'freeDelivery', 'images']

    def get_count(self, obj):
        return 1

    def get_freeDelivery(self, obj):
        return True

    def get_images(self, obj):
        if obj.image:
            return [{'src': obj.image.url, 'alt': obj.name}]
        return [{'src': '/static/frontend/assets/img/default-product.png', 'alt': 'no image'}]



# -------------------- Review --------------------
class ReviewSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source='user.username')
    email = serializers.EmailField(source='user.email')
    rate = serializers.IntegerField(source='rating')
    product_id = serializers.IntegerField(source='product.id')

    class Meta:
        model = Review
        fields = ['id', 'product_id', 'author', 'email', 'text', 'rate', 'created_at']
        extra_kwargs = {'created_at': {'read_only': True}}


# -------------------- CartItem --------------------
class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'quantity']


# -------------------- Order --------------------
class OrderSerializer(serializers.ModelSerializer):
    products = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'products', 'total_price', 'delivery_method', 'payment_method', 'is_paid', 'created_at']

    def get_products(self, obj):
        return ProductSerializer([item.product for item in obj.items.all()], many=True).data


# -------------------- Sale --------------------
class SaleSerializer(serializers.ModelSerializer):
    product = ProductSerializer()

    class Meta:
        model = Sale
        fields = ['id', 'title', 'description', 'discount_percent', 'start_date', 'end_date', 'is_active', 'product']


# -------------------- Banner --------------------
class BannerSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Banner
        fields = ['id', 'title', 'image', 'link', 'is_active']

    def get_image(self, obj):
        if obj.image:
            return {'src': obj.image.url, 'alt': obj.title}
        return {'src': '/static/frontend/assets/img/default-banner.png', 'alt': 'no image'}


# -------------------- Tag --------------------
class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']
