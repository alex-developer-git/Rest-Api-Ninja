from decimal import Decimal
from django.db import transaction
from django.shortcuts import get_object_or_404
from ninja_jwt.authentication import JWTAuth
from ninja import Router
from .models import Cart, CartItem, Order, OrderItem, Product
from .schemas import (CartItemCreateSchema, CartItemOutSchema, CartItemUpdateSchema, CartOutSchema,
                      OrderItemOutSchema, OrderOutSchema, OrderStatusUpdateSchema, ProductCreateSchema,
                      ProductOutSchema,
                      ProductUpdateSchema, )

router = Router(auth=JWTAuth())


def get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def serialize_product(product: Product):
    return {"id": product.id, "name": product.name, "description": product.description, "price": product.price,
            "stock": product.stock, "is_active": product.is_active, }


def serialize_cart(cart: Cart):
    items_data = []
    for item in cart.items.select_related("product").all():
        items_data.append({"id": item.id, "product_id": item.product.id, "product_name": item.product.name,
                           "price": item.product.price, "quantity": item.quantity, "subtotal": item.subtotal, })
    return {"id": cart.id, "user_id": cart.user_id, "items": items_data, "total_amount": cart.total_amount, }


def serialize_order(order: Order):
    items_data = []
    for item in order.items.select_related("product").all():
        items_data.append(
            {"id": item.id, "product_id": item.product.id, "product_name": item.product.name, "price": item.price,
             "quantity": item.quantity, "subtotal": item.subtotal, })
    return {"id": order.id, "user_id": order.user_id, "status": order.status, "total_amount": order.total_amount,
            "items": items_data, "created_at": order.created_at.isoformat(), }


@router.get("/", response=list[ProductOutSchema])
def list_products(request):
    products = Product.objects.all()
    return [serialize_product(product) for product in products]


@router.get("/{product_id}", response=ProductOutSchema)
def get_product(request, product_id: int):
    product = get_object_or_404(Product, id=product_id)
    return serialize_product(product)


@router.post("/", response=ProductOutSchema)
def create_product(request, payload: ProductCreateSchema):
    product = Product.objects.create(**payload.dict())
    return serialize_product(product)


@router.put("/{product_id}", response=ProductOutSchema)
def update_product(request, product_id: int, payload: ProductUpdateSchema):
    product = get_object_or_404(Product, id=product_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(product, attr, value)
    product.save()
    return serialize_product(product)


@router.delete("/{product_id}")
def delete_product(request, product_id: int):
    product = get_object_or_404(Product, id=product_id)
    product.delete()
    return {"success": True}


@router.get("/cart", response=CartOutSchema)
def get_cart(request):
    cart = get_or_create_cart(request.user)
    return serialize_cart(cart)


@router.post("/cart/items", response=CartOutSchema)
def add_to_cart(request, payload: CartItemCreateSchema):
    cart = get_or_create_cart(request.user)
    product = get_object_or_404(Product, id=payload.product_id, is_active=True)
    if product.stock < payload.quantity:
        return 400, {"message": "Not enough stock available"}
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product,
                                                        defaults={"quantity": payload.quantity})
    if not created:
        new_quantity = cart_item.quantity + payload.quantity
        if product.stock < new_quantity:
            return 400, {"message": "Not enough stock available"}
        cart_item.quantity = new_quantity
        cart_item.save()
    return serialize_cart(cart)


@router.put("/cart/items/{item_id}", response={200: CartOutSchema, 400: dict})
def update_cart_item(request, item_id: int, payload: CartItemUpdateSchema):
    cart = get_or_create_cart(request.user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    if cart_item.product.stock < payload.quantity:
        return 400, {"message": "Not enough stock available"}
    cart_item.quantity = payload.quantity
    cart_item.save()
    return 200, serialize_cart(cart)


@router.delete("/cart/items/{item_id}", response=CartOutSchema)
def remove_from_cart(request, item_id: int):
    cart = get_or_create_cart(request.user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    cart_item.delete()
    return serialize_cart(cart)


@router.delete("/cart/clear")
def clear_cart(request):
    cart = get_or_create_cart(request.user)
    cart.items.all().delete()
    return {"success": True}


@router.post("/orders/checkout", response={201: OrderOutSchema, 400: dict})
@transaction.atomic
def checkout(request):
    cart = get_or_create_cart(request.user)
    cart_items = list(cart.items.select_related("product").all())
    if not cart_items:
        return 400, {"message": "Cart is empty"}

    for item in cart_items:
        if not item.product.is_active:
            return 400, {"message": f"Product '{item.product.name}' is inactive"}
        if item.product.stock < item.quantity:
            return 400, {"message": f"Not enough stock for '{item.product.name}'"}

    order = Order.objects.create(user=request.user, status=Order.Status.PENDING, total_amount=Decimal("0.00"), )
    total = Decimal("0.00")
    for item in cart_items:
        product = item.product
        OrderItem.objects.create(order=order, product=product, quantity=item.quantity, price=product.price, )
        product.stock -= item.quantity
        product.save(update_fields=["stock"])
        total += product.price * item.quantity
    order.total_amount = total
    order.save(update_fields=["total_amount"])
    cart.items.all().delete()
    return 201, serialize_order(order)


@router.get("/orders", response=list[OrderOutSchema])
def list_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
    return [serialize_order(order) for order in orders]


@router.get("/orders/{order_id}", response=OrderOutSchema)
def get_order(request, order_id: int):
    order = get_object_or_404(Order.objects.prefetch_related("items__product"), id=order_id, user=request.user)
    return serialize_order(order)


@router.patch("/orders/{order_id}/status", response={200: OrderOutSchema, 400: dict})
def update_order_status(request, order_id: int, payload: OrderStatusUpdateSchema):
    order = get_object_or_404(Order.objects.prefetch_related("items__product"), id=order_id, user=request.user)
    allowed_statuses = {choice[0] for choice in Order.Status.choices}
    if payload.status not in allowed_statuses:
        return 400, {"message": "Invalid order status"}
    order.status = payload.status
    order.save(update_fields=["status"])
    return 200, serialize_order(order)
