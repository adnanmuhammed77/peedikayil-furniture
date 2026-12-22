from django import forms
from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Customer, Order, OrderItem, Product

admin.site.site_header = "Peedikayil Furniture"
admin.site.site_title = "Peedikayil Admin"
admin.site.index_title = "Store overview"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("preview", "name", "category", "price", "visible")
    list_display_links = ("preview", "name")
    list_editable = ("price", "visible")
    list_filter = ("visible", "category")
    search_fields = ("name", "description")
    readonly_fields = ("preview",)
    list_per_page = 10

    @admin.display(description="Photo")
    def preview(self, obj):
        if obj and obj.image:
            return format_html('<img class="product-photo" width="64" height="64" src="{}" alt="{}">', obj.image.url, obj.name)
        return "No photo"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    readonly_fields = ("user",)
    list_display = ("name", "user", "phone", "email")
    search_fields = ("name", "phone", "email")


class ItemForm(forms.ModelForm):
    def clean_product(self):
        product = self.cleaned_data["product"]
        if not product and (not self.instance.pk or self.instance.product_id):
            raise forms.ValidationError("Choose a product.")
        return product


class ItemInline(admin.TabularInline):
    model = OrderItem
    form = ItemForm
    readonly_fields = ("product_name",)
    fields = ("product", "product_name", "quantity", "unit_price")
    min_num = 1
    extra = 0

    def get_formset(self, request, obj=None, **kwargs):
        return super().get_formset(request, obj, validate_min=True, **kwargs)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "recipient", "created", "status", "amount")
    list_filter = ("status", "created")
    search_fields = ("=id", "customer__name", "customer__phone", "recipient", "phone")
    readonly_fields = ("created", "amount")
    inlines = (ItemInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("customer").prefetch_related("items")

    @admin.display(description="Total")
    def amount(self, obj):
        return f"${obj.total:,.2f}" if obj and obj.pk else "Calculated after saving"
