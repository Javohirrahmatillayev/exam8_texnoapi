# Texnomart API

A REST API for an electronics shop: categories, products, images, orders and comments.

## Features

- JWT login with access and refresh tokens
- Everyone can read the catalogue, only admins can change it
- The server sets the price and status of an order and takes the items from stock in one transaction
- Users see only their own orders, and only the author or an admin can change a comment

## Stack

Python 3.13, Django 6, Django REST Framework, Simple JWT, SQLite

## Endpoints

| Path | What it does |
|---|---|
| `/api/token/`, `/api/token/refresh/` | Log in, refresh a token |
| `/api/categories/`, `/api/products/`, `/api/images/` | Catalogue |
| `/api/categories/<id>/products/` | Products in a category |
| `/api/products/<id>/comments/` | Comments on a product |
| `/api/orders/` | Create and view your orders |
| `/api/comments/` | Comments |

## Run it locally

```bash
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

On a server, set `SECRET_KEY`, `DEBUG=0` and `ALLOWED_HOSTS`.

## Tests

```bash
python manage.py test
```

## Credits

Built with AI coding tools.
