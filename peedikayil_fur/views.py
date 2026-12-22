from django.shortcuts import render

from store.models import Product


def home(request):
    return render(request, 'furni/index.html')


def products(request):
    return render(request, 'furni/shop.html', {
        'products': Product.objects.filter(visible=True),
    })


def about(request):
    return render(request, 'furni/about.html')


def services(request):
    return render(request, 'furni/services.html')


def blog(request):
    return render(request, 'furni/blog.html')


def contact(request):
    return render(request, 'furni/contact.html')
