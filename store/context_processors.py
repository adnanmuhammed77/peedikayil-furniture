from .models import Order, Product


def customer_orders(user):
    return Order.objects.filter(customer__user=user).prefetch_related("items").order_by("-created", "-pk")


def catalogue(request):
    context = {"featured_products": Product.objects.filter(visible=True)[:3]}
    if request.user.is_authenticated:
        context["recent_orders"] = customer_orders(request.user)[:3]
    return context
