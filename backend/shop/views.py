from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
from django.conf import settings
from django.core.files.storage import default_storage
from django.utils.crypto import get_random_string
from django.db.models import Q, Prefetch
from django.http import JsonResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
from .models import Product, Category, Review, Sale, Banner, Tag, Order
from .serializers import (
    ProductSerializer, CategorySerializer, UserSerializer, SaleSerializer,
    BannerSerializer, TagSerializer, OrderSerializer, ReviewSerializer,
    UserUpdateSerializer, PasswordChangeSerializer
)
import json
import os

User = get_user_model()

# -------------------- ENDPOINTS --------------------

def banners(request):
    banners = Banner.objects.filter(is_active=True)
    serializer = BannerSerializer(banners, many=True)
    return JsonResponse(serializer.data, safe=False)

def categories(request):
    categories = Category.objects.filter(is_active=True)
    serializer = CategorySerializer(categories, many=True)
    return JsonResponse(serializer.data, safe=False)

def catalog(request):
    products = Product.objects.filter(is_active=True).select_related('category').prefetch_related('tags')

    page = int(request.GET.get('currentPage', 1))
    limit = int(request.GET.get('limit', 20))
    search_query = request.GET.get('filter[name]', '').strip()
    min_price = request.GET.get('filter[minPrice]', 0)
    max_price = request.GET.get('filter[maxPrice]', 1000000)
    category_id = request.GET.get('category', None)
    free_delivery = request.GET.get('filter[freeDelivery]', None)
    available = request.GET.get('filter[available]', None)
    sort = request.GET.get('sort', 'date')
    sort_type = request.GET.get('sortType', 'desc')
    tags_param = request.GET.getlist('tags[]')

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    try:
        min_price = float(min_price)
        max_price = float(max_price)
        products = products.filter(price__gte=min_price, price__lte=max_price)
    except (ValueError, TypeError):
        pass

    if category_id:
        products = products.filter(category_id=category_id)

    if tags_param:
        products = products.filter(tags__id__in=tags_param).distinct()

    if free_delivery == 'true':
        pass

    if available == 'true':
        pass

    sort_mapping = {
        'price': 'price',
        'rating': 'reviews__rating',
        'date': 'created_at',
        'reviews': 'reviews__count'
    }

    sort_field = sort_mapping.get(sort, 'created_at')
    if sort_type == 'desc':
        sort_field = f'-{sort_field}'

    products = products.order_by(sort_field)

    paginator = Paginator(products, limit)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    serializer = ProductSerializer(page_obj.object_list, many=True)

    data = {
        "items": serializer.data,
        "currentPage": page_obj.number,
        "lastPage": paginator.num_pages,
        "totalCount": paginator.count
    }
    return JsonResponse(data)


def products_popular(request):
    if request.method != "GET":
        return HttpResponse(status=405)

    products = Product.objects.filter(is_active=True)[:10]
    serializer = ProductSerializer(products, many=True)
    return JsonResponse(serializer.data, safe=False)


def products_limited(request):
    if request.method != "GET":
        return HttpResponse(status=405)

    products = Product.objects.filter(is_active=True, limited_edition=True)
    serializer = ProductSerializer(products, many=True)
    return JsonResponse(serializer.data, safe=False)

@csrf_exempt
def sales(request):
    if request.method == "GET":
        sales_qs = Sale.objects.filter(is_active=True).select_related('product')
        serializer = SaleSerializer(sales_qs, many=True)
        data = {
            'items': serializer.data,
            'currentPage': 1,
            'lastPage': 1
        }
        return JsonResponse(data)

@csrf_exempt
def basket(request):
    if 'basket' not in request.session:
        request.session['basket'] = []

    if request.method == "GET":
        return JsonResponse(request.session['basket'], safe=False)

    elif request.method == "POST":
        body = json.loads(request.body)
        prod_id = body['id']
        qty = body.get('quantity', 1)

        for item in request.session['basket']:
            if item['id'] == prod_id:
                item['count'] += qty
                break
        else:
            product = Product.objects.filter(id=prod_id).first()
            if product:
                serializer = ProductSerializer(product)
                new_item = serializer.data
                new_item['count'] = qty
                new_item['price'] = float(new_item['price'])
                request.session['basket'].append(new_item)

        request.session.modified = True
        return JsonResponse(request.session['basket'], safe=False)

    elif request.method == "DELETE":
        body = json.loads(request.body)
        prod_id = body['id']
        qty = body.get('quantity', 1)

        for item in request.session['basket']:
            if item['id'] == prod_id:
                item['count'] -= qty
                if item['count'] <= 0:
                    request.session['basket'].remove(item)
                break

        request.session.modified = True
        return JsonResponse(request.session['basket'], safe=False)

    return HttpResponse(status=500)


def sign_in(request):
    if request.method != "POST":
        return HttpResponse(status=405)

    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    username = body.get('username')
    password = body.get('password')

    if not username or not password:
        return JsonResponse({'error': 'Username and password required'}, status=400)

    user = authenticate(request, username=username, password=password)
    if user:
        login(request, user)
        return JsonResponse({'success': True, 'username': user.username})
    else:
        return JsonResponse({'error': 'Invalid credentials'}, status=400)


def sign_up(request):
    if request.method != "POST":
        return HttpResponse(status=405)

    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    username = body.get('username')
    password = body.get('password')
    email = body.get('email', '')

    if not username or not password:
        return JsonResponse({'error': 'Username and password required'}, status=400)

    if User.objects.filter(username=username).exists():
        return JsonResponse({'error': 'Username already exists'}, status=400)

    user = User.objects.create_user(username=username, email=email, password=password)
    return JsonResponse({'success': True, 'user_id': user.id, 'username': user.username})


def sign_out(request):
    if request.method != "POST":
        return HttpResponse(status=405)

    logout(request)
    return JsonResponse({'success': True})


def product(request, id):
    product = get_object_or_404(Product, id=id)

    product_data = ProductSerializer(product).data

    reviews = Review.objects.filter(product=product, is_deleted=False).select_related('user').order_by('-created_at')
    reviews_data = ReviewSerializer(reviews, many=True).data

    product_data['reviews'] = reviews_data

    return JsonResponse(product_data)


def product_reviews(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentication required'}, status=403)

        body = json.loads(request.body)
        text = body.get('text', '').strip()
        rating = body.get('rating', 5)

        if not text:
            return JsonResponse({'error': 'Review text is required'}, status=400)

        review = Review.objects.create(
            product=product,
            user=request.user,
            text=text,
            rating=rating
        )
        return JsonResponse({'success': True, 'review_id': review.id})

    reviews_qs = Review.objects.filter(product=product, is_deleted=False).select_related('user').order_by('-created_at')
    serializer = ReviewSerializer(reviews_qs, many=True)
    return JsonResponse(serializer.data, safe=False)


def tags(request):
    tags_qs = Tag.objects.all()
    serializer = TagSerializer(tags_qs, many=True)
    return JsonResponse(serializer.data, safe=False)

@csrf_exempt
def profile(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=403)

    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return JsonResponse(serializer.data)

    elif request.method == 'POST':
        body = json.loads(request.body)
        serializer = UserUpdateSerializer(request.user, data=body, partial=True)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=400)

@csrf_exempt
def profile_password(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=403)

    if request.method == 'POST':
        body = json.loads(request.body)
        serializer = PasswordChangeSerializer(data=body)
        if serializer.is_valid():
            if not request.user.check_password(serializer.validated_data['old_password']):
                return JsonResponse({'old_password': ['Incorrect password']}, status=400)
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()
            return HttpResponse(status=200)
        return JsonResponse(serializer.errors, status=400)



def avatar(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=403)

    if request.method == 'POST':
        uploaded_file = request.FILES.get('avatar')
        if not uploaded_file:
            return JsonResponse({'error': 'No file uploaded'}, status=400)

        ext = os.path.splitext(uploaded_file.name)[1]
        filename = f"{get_random_string(12)}{ext}"
        avatar_path = os.path.join('avatars', filename)

        os.makedirs(os.path.join(settings.MEDIA_ROOT, 'avatars'), exist_ok=True)

        with default_storage.open(avatar_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        request.user.avatar = avatar_path
        request.user.save()

        avatar_url = f"{settings.MEDIA_URL}{avatar_path}"
        return JsonResponse({'avatar': avatar_url})

    return HttpResponse(status=405)


@csrf_exempt
def orders(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=403)

    if request.method == 'GET':
        orders_qs = Order.objects.filter(user=request.user)
        serializer = OrderSerializer(orders_qs, many=True)
        return JsonResponse(serializer.data, safe=False)

    elif request.method == 'POST':
        return JsonResponse({
            "success": True,
            "message": "Операция выполнена успешно"
        }, status=200)

    return HttpResponse(status=405)


def order(request, id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=403)

    order_obj = get_object_or_404(Order, id=id, user=request.user)
    serializer = OrderSerializer(order_obj)
    return JsonResponse(serializer.data)


@csrf_exempt
def payment(request, id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=403)

    if request.method == 'POST':
        # Просто возвращаем успешный статус, ничего не делая
        return JsonResponse({
            "success": True,
            "message": "Оплата прошла успешно"
        }, status=200)

    return JsonResponse({'error': 'Method not allowed'}, status=405)

def popular_tags(request):
    from django.db.models import Count

    tags = Tag.objects.annotate(
        product_count=Count('products', filter=Q(products__is_active=True))
    ).filter(product_count__gt=0).order_by('-product_count')[:10]

    data = [{
        'id': tag.id,
        'name': tag.name,
        'count': tag.product_count
    } for tag in tags]

    return JsonResponse(data, safe=False)
