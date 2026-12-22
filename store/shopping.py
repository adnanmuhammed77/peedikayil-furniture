from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CheckoutForm
from .models import CartItem, Customer, Order, OrderItem, Product


@transaction.atomic
def merge_cart(request):
    guest = request.session.pop("guest_cart", {})
    for product in Product.objects.filter(pk__in=guest, visible=True):
        line, _ = CartItem.objects.select_for_update().get_or_create(
            user=request.user, product=product, defaults={"quantity": 0})
        line.quantity = min(999, line.quantity + guest[str(product.pk)])
        line.save()


def summary(request, lock=False):
    if request.user.is_authenticated:
        rows = CartItem.objects.filter(user=request.user).select_related("product").order_by("pk")
        if lock:
            rows = rows.select_for_update()
        lines = list(rows)
    else:
        guest = request.session.get("guest_cart", {})
        lines = [CartItem(product=p, quantity=guest[str(p.pk)])
                 for p in Product.objects.filter(pk__in=guest)]
    for line in lines:
        line.subtotal = line.quantity * line.product.price
    return {
        "lines": lines,
        "total": sum(line.subtotal for line in lines),
        "unavailable": any(not line.product.visible for line in lines),
    }


def cart(request):
    return render(request, "furni/cart.html", summary(request))


@require_POST
@transaction.atomic
def change_cart(request, pk):
    action = request.POST.get("action")
    guest = request.session.get("guest_cart", {})
    signed_in = request.user.is_authenticated
    rows = CartItem.objects.filter(user=request.user, product_id=pk) if signed_in else None
    if action == "remove":
        if signed_in:
            rows.delete()
        else:
            guest.pop(str(pk), None)
            request.session["guest_cart"] = guest
        return redirect("cart")

    product = get_object_or_404(Product, pk=pk, visible=True)
    row = rows.select_for_update().first() if signed_in else None
    current = row.quantity if row else guest.get(str(pk), 0)
    try:
        quantity = current + 1 if action == "add" else int(request.POST.get("quantity", ""))
    except ValueError:
        quantity = 0
    if action not in ("add", "update") or not 1 <= quantity <= 999:
        messages.error(request, "Choose a quantity between 1 and 999.")
    elif signed_in:
        CartItem.objects.update_or_create(user=request.user, product=product,
                                          defaults={"quantity": quantity})
    else:
        guest[str(pk)] = quantity
        request.session["guest_cart"] = guest
    return redirect("cart")


@login_required(login_url="login")
@transaction.atomic
def checkout(request):
    data = summary(request, lock=request.method == "POST")
    if not data["lines"] or data["unavailable"]:
        return redirect("cart")
    customer = Customer.objects.filter(user=request.user).first()
    form = CheckoutForm(request.POST if request.method == "POST" else None, initial={
        "recipient": customer.name if customer else request.user.get_username(),
        "phone": customer.phone if customer else "",
        "address": customer.address if customer else "",
    })
    snapshot = [[i.product_id, i.quantity, str(i.product.price), i.product.name] for i in data["lines"]]
    if request.method == "POST":
        review = request.session.get("review", {})
        if review.get("id") != request.POST.get("review") or review.get("items") != snapshot:
            messages.error(request, "Your cart or prices changed. Review the current total before ordering.")
        elif form.is_valid():
            details = form.cleaned_data
            if not customer:
                customer = Customer.objects.create(user=request.user, name=details["recipient"],
                                                   email=request.user.email)
            order = Order.objects.create(customer=customer, payment_method="Pay on delivery",
                                         checkout_id=review["id"], **details)
            for line in data["lines"]:
                OrderItem.objects.create(order=order, product=line.product,
                                         quantity=line.quantity, unit_price=line.product.price)
            CartItem.objects.filter(user=request.user, pk__in=[i.pk for i in data["lines"]]).delete()
            request.session.pop("review")
            request.session["last_order"] = order.pk
            return redirect("thankyou")
    token = str(uuid4())
    request.session["review"] = {"id": token, "items": snapshot}
    return render(request, "furni/checkout.html", {**data, "form": form, "review": token})


@login_required(login_url="login")
def thankyou(request):
    order = Order.objects.filter(pk=request.session.get("last_order"), customer__user=request.user).first()
    if not order:
        return redirect("cart")
    return render(request, "furni/thankyou.html", {"order": order})
