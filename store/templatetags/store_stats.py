from django import template
from django.contrib import admin
from django.urls import reverse

from store.models import Category, Customer, Order, Product

register = template.Library()


@register.simple_tag
def store_metrics(request):
    cards = []
    for model in (Product, Category, Customer, Order):
        if not admin.site.is_registered(model) or not admin.site.get_model_admin(model).has_view_permission(request):
            continue
        url = reverse(f"admin:store_{model._meta.model_name}_changelist")
        cards.append((model._meta.verbose_name_plural.title(), model.objects.count(), url))
    return cards
