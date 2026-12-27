# Peedikayil Furniture

A Django furniture storefront where customers can browse products, save a cart, place pay-on-delivery orders, and track their purchases. Store staff manage products, customers, and orders in Django admin.

![Peedikayil Furniture homepage with featured chairs](docs/screenshots/home.png)

## Shopping and order management

- Search by product name, narrow results by category and sort by price. Share a filtered view by copying its URL.
- Guests can build a cart before signing in. Their selections merge into their account cart when they sign in or register.
- Checkout records delivery details, product names, quantities, and prices. Customers review the new total if a price changes before submission.
- The profile panel shows recent purchases. The order history lists delivery details and the current status of each order.
- Staff can upload product photos, set prices, hide unavailable items, and update order statuses from the dashboard.

| Product catalogue | Customer sign-in |
| --- | --- |
| ![Shop with product prices and cart buttons](docs/screenshots/products.png) | ![Customer login page](docs/screenshots/login.png) |

## Run locally on Windows

Use Python 3.13 and PowerShell from the project directory.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
~~~

Open the [storefront](http://127.0.0.1:8000/) or [admin dashboard](http://127.0.0.1:8000/admin/). A fresh database starts empty. Add products through **Store → Products** and mark them visible to populate the shop. Assign categories to visible products to populate the category filter.

## Tests

~~~powershell
.\.venv\Scripts\python.exe manage.py test store
~~~

## Project layout

| Directory | Contents |
| --- | --- |
| peedikayil_fur/ | Django settings and routing |
| store/ | Models, admin, authentication, checkout and tests |
| templates/ | Storefront and admin HTML |
| static/ | Stylesheets, JavaScript and design assets |
| media/ | Local uploads, excluded from Git |

## Development notes

This project uses Django, SQLite, Pillow and Bootstrap. The default settings are for local development. Set DJANGO_SECRET_KEY for a managed secret or allow Django settings to generate a local key on first run. Keep the database, uploads and local key private. Online payment processing is not included.

The storefront adapts the [Furni template by Untree.co](https://untree.co/). Original template and third-party asset licenses apply.
