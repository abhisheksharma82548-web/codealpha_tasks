# NEXORA – Luxury E-Commerce Website

**NEXORA** is a modern and responsive luxury e-commerce website built using Python and Django. It features a premium black-and-gold design with a smooth shopping experience.

## Features

- Luxury homepage and responsive design
- Product listing and product details
- Product search functionality
- Add to cart and cart management
- Quantity update and remove items
- Secure user registration and login
- Customer profile management
- Checkout and order placement
- Order history for customers
- Automatic stock management
- Django admin panel for product and order management

## Technologies Used

- Python
- Django
- HTML5
- CSS3
- SQLite
- JavaScript

## Project Structure

```text
NEXORA-Ecommerce/
│
├── config/
├── store/
│   ├── migrations/
│   └── templates/
├── manage.py
├── main.py
└── .gitignore
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/abhisheksharma82548-web/NEXORA-Ecommerce.git
```

2. Open the project folder:

```bash
cd NEXORA-Ecommerce
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

5. Install Django:

```bash
pip install Django
```

6. Apply migrations:

```bash
python manage.py migrate
```

7. Create an admin account:

```bash
python manage.py createsuperuser
```

8. Run the development server:

```bash
python manage.py runserver
```

9. Open the website:

http://127.0.0.1:8000/

Admin panel:

http://127.0.0.1:8000/admin/

## Admin Setup

After creating a superuser, log in to the Django admin panel and add products to start using the store.

## Developer

**Abhishek Sharma**

GitHub: https://github.com/abhisheksharma82548-web

## Project

NEXORA – Luxury E-Commerce Website

Developed as part of the CodeAlpha Full Stack Development Internship.