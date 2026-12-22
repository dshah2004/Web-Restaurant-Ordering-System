# Restaurant Order & Table Reservation Management System

## Project Overview

A web-based Restaurant Management System that allows customers to browse the menu, add food items to a cart, place orders, and reserve tables.

The backend is developed using Django and Django REST Framework, while the frontend uses HTML, CSS, and JavaScript.

## Technologies Used

**Backend**
- Python
- Django
- Django REST Framework
- SQLite

**Frontend**
- HTML
- CSS
- JavaScript

## Features

- Display available food menu items with images and prices.
- Search menu items.
- Add food items to a shopping cart.
- Update item quantities and calculate the total.
- Place customer orders.
- View and update order statuses.
- Make table reservations.
- Validate reservation dates and guest capacity.
- Manage menu items, orders, and reservations through Django Admin.

## Project Structure

```text
RestaurantManagment/
│
├── config/
├── restaurant/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── venv/
├── db.sqlite3
├── manage.py
└── README.md
```

## Installation and Setup

### 1. Clone or download the project

Open the project folder in VS Code.

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install django djangorestframework django-cors-headers
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Start the Django backend

```bash
python manage.py runserver
```

Backend URL:

http://127.0.0.1:8000/

### 6. Start the frontend

Open a second terminal:

```bash
cd frontend
python -m http.server 5500
```

Frontend URL:

http://127.0.0.1:5500/

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/menu/` | Get available menu items |
| GET | `/api/menu/?search=pizza` | Search menu items |
| GET | `/api/orders/` | Get all orders |
| POST | `/api/orders/` | Create a new order |
| PATCH | `/api/orders/{id}/status/` | Update order status |
| POST | `/api/reservations/` | Create a table reservation |

## Django Admin

Access the administration panel:

http://127.0.0.1:8000/admin/

Log in using your Django superuser credentials.

## Database

SQLite is used as the database for storing menu items, orders, order items, and reservations.

## Author

Developed as a Restaurant Order & Table Reservation Management System project.