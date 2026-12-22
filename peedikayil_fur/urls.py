from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from store import shopping, views as accounts
from . import views

urlpatterns = [
    path('profile/', accounts.profile, name='profile'),
    path('login/', accounts.CustomerLogin.as_view(), name='login'),
    path('register/', accounts.register, name='register'),
    path('logout/', accounts.LogoutView.as_view(next_page='home'), name='logout'),
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('products/', views.products, name='products'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('blog/', views.blog, name='blog'),
    path('contact/', views.contact, name='contact'),
    path('cart/<int:pk>/', shopping.change_cart, name='change_cart'),
    path('cart/', shopping.cart, name='cart'),
    path('checkout/', shopping.checkout, name='checkout'),
    path('thankyou/', shopping.thankyou, name='thankyou'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
