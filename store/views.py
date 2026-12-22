from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.views.decorators.cache import never_cache

from .context_processors import customer_orders
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import RegistrationForm
from .models import Customer
from .shopping import merge_cart


class CustomerLogin(LoginView):
    template_name = "furni/account.html"
    next_page = "home"

    def form_valid(self, form):
        response = super().form_valid(form)
        merge_cart(self.request)
        return response


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegistrationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            Customer.objects.create(user=user, name=user.username, email=user.email)
        login(request, user)
        merge_cart(request)
        return redirect("checkout" if request.GET.get("checkout") else "home")
    return render(request, "furni/account.html", {"form": form, "registering": True})


@never_cache
@login_required(login_url="login")
def profile(request):
    orders = Paginator(customer_orders(request.user), 10).get_page(request.GET.get("page"))
    return render(request, "furni/profile.html", {"orders": orders})
