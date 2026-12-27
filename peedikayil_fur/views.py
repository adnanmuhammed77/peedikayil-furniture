from django.shortcuts import render

from store.models import Category, Product


def home(request):
    return render(request, 'furni/index.html')


def products(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    sort = request.GET.get('sort', '')
    products = Product.objects.filter(visible=True)
    categories = Category.objects.filter(product__visible=True).distinct()
    if query:
        products = products.filter(name__icontains=query)
    if category:
        products = products.filter(category__name=category)
    if sort in ('price', '-price'):
        products = products.order_by(sort, '-pk')
    else:
        sort = ''

    return render(request, 'furni/shop.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'category': category,
        'sort': sort,
    })


def about(request):
    return render(request, 'furni/about.html')


def services(request):
    return render(request, 'furni/services.html')


def blog(request):
    return render(request, 'furni/blog.html')


def contact(request):
    return render(request, 'furni/contact.html')
