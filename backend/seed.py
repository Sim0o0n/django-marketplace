from shop.models import User, Category, Product, Review, CartItem, Order

# --- Пользователь ---
user, _ = User.objects.get_or_create(
    username="testuser",
    defaults={
        "password": "123456",
        "role": "customer",
        "phone": "+79998887766",
    },
)
if not user.has_usable_password():
    user.set_password("123456")
    user.save()

# --- Категории ---
categories = ["Electronics", "Fashion", "Books", "Home"]
category_objs = []
for name in categories:
    cat, _ = Category.objects.get_or_create(name=name)
    category_objs.append(cat)

# --- Продукты ---
products = [
    {"name": "Laptop", "price": 1200, "description": "Мощный ноутбук", "category": category_objs[0]},
    {"name": "T-Shirt", "price": 20, "description": "Футболка с принтом", "category": category_objs[1]},
    {"name": "Book: Python 101", "price": 35, "description": "Книга по Python", "category": category_objs[2]},
    {"name": "Coffee Mug", "price": 12, "description": "Кружка для кофе", "category": category_objs[3]},
]

product_objs = []
for p in products:
    product, _ = Product.objects.get_or_create(
        name=p["name"],
        defaults={
            "price": p["price"],
            "description": p["description"],
            "category": p["category"],
            "image": "products/default.jpg",
        }
    )
    product_objs.append(product)

# --- Отзывы ---
for product in product_objs:
    Review.objects.get_or_create(
        product=product,
        user=user,
        defaults={
            "text": f"Очень нравится {product.name}!",
            "rating": 5
        }
    )

# --- Корзина ---
cart_item, _ = CartItem.objects.get_or_create(
    user=user,
    product=product_objs[0],
    defaults={"quantity": 2}
)

# --- Заказ ---
order, _ = Order.objects.get_or_create(
    user=user,
    total_price=cart_item.product.price * cart_item.quantity,
    delivery_method="standard",
    payment_method="card",
    defaults={"comment": "Первый заказ"}
)
order.items.add(cart_item)

print("База успешно заполнена!")
