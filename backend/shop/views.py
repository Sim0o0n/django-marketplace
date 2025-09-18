from django.shortcuts import get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Product, Category, Review, Sale, Banner, Tag, CartItem, Order
from .serializers import (ProductSerializer, CategorySerializer, UserSerializer, SaleSerializer,
                          BannerSerializer, TagSerializer, CartItemSerializer, OrderSerializer, ReviewSerializer)
import json
from random import randrange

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
    products = Product.objects.filter(is_active=True)
    serializer = ProductSerializer(products, many=True)
    data = {
        "items": serializer.data,
        "currentPage": 1,
        "lastPage": 1
    }
    return JsonResponse(data)

def products_popular(request):
    products = Product.objects.filter(is_active=True)[:10]
    serializer = ProductSerializer(products, many=True)
    return JsonResponse(serializer.data, safe=False)

def products_limited(request):
    products = Product.objects.filter(is_active=True, limited_edition=True)
    serializer = ProductSerializer(products, many=True)
    return JsonResponse(serializer.data, safe=False)

def sales(request):
    sales_qs = Sale.objects.filter(is_active=True)
    serializer = SaleSerializer(sales_qs, many=True)
    data = {
        'items': serializer.data,
        'currentPage': 1,
        'lastPage': 1
    }
    return JsonResponse(data)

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
    if request.method == "POST":
        body = json.loads(request.body)
        user = authenticate(request, username=body['username'], password=body['password'])
        if user:
            login(request, user)
            return HttpResponse(status=200)
        return HttpResponse(status=500)
    return HttpResponse(status=405)

def sign_up(request):
    if request.method == "POST":
        body = json.loads(request.body)
        user = User.objects.create_user(
            username=body['username'],
            email=body.get('email', ''),
            password=body['password']
        )
        return HttpResponse(status=200)
    return HttpResponse(status=405)

def sign_out(request):
    logout(request)
    return HttpResponse(status=200)

def product(request, id):
    product = get_object_or_404(Product, id=id)
    serializer = ProductSerializer(product)
    return JsonResponse(serializer.data)

def product_reviews(request, id):
    reviews_qs = Review.objects.filter(product_id=id)
    serializer = ReviewSerializer(reviews_qs, many=True)
    return JsonResponse(serializer.data, safe=False)

def tags(request):
    tags_qs = Tag.objects.all()
    serializer = TagSerializer(tags_qs, many=True)
    return JsonResponse(serializer.data, safe=False)

def profile(request):
    if request.user.is_authenticated:
        if request.method == 'GET':
            serializer = UserSerializer(request.user)
            return JsonResponse(serializer.data)
        elif request.method == 'POST':
            body = json.loads(request.body)
            request.user.username = body.get('fullName', request.user.username)
            request.user.email = body.get('email', request.user.email)
            request.user.save()
            serializer = UserSerializer(request.user)
            return JsonResponse(serializer.data)
    return HttpResponse(status=403)

def profile_password(request):
    return HttpResponse(status=200)

def avatar(request):
    return HttpResponse(status=200)

def orders(request):
    if request.method == 'GET':
        orders_qs = Order.objects.filter(user=request.user)
        serializer = OrderSerializer(orders_qs, many=True)
        return JsonResponse(serializer.data, safe=False)
    elif request.method == 'POST':
        return JsonResponse({"orderId": 123})
    return HttpResponse(status=500)

def order(request, id):
    order_obj = get_object_or_404(Order, id=id)
    serializer = OrderSerializer(order_obj)
    return JsonResponse(serializer.data)

def payment(request, id):
    return HttpResponse(status=200)
