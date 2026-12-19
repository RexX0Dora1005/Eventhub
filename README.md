<div align="center">

# 🎟️ EventHub

### Tech Conference Management Backend

A RESTful backend service for managing tech conferences and webinars, built with **Django** and **Django REST Framework**.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.x-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-REST%20API-A30000)
![Tests](https://img.shields.io/badge/tests-5%20passing-brightgreen)
![Postman](https://img.shields.io/badge/Postman-tested-FF6C37?logo=postman&logoColor=white)

</div>

---

## 📖 About

EventHub is a backend system for a growing tech conference and webinar platform. It gives mobile apps (iOS/Android) and React frontends a lightweight JSON API to view, create, update, filter and delete conference events.

This project was built for **DTI412: Special Topic in Application Development (Backend with Django)** and solves three main problems:

| Problem | Solution |
|---|---|
| Legacy username login | A custom user model that logs in with **email** |
| Slow event catalog (N+1 queries) | `select_related` and `prefetch_related` to cut the query count |
| No API for mobile apps | Full **CRUD REST API** with filtering, search and ordering |

---

## ✨ Features

- 🔐 **Email-based authentication** with a custom `CustomUser` model (no username)
- 🗂️ **Events and categories** with an organizer and an attendee list
- ⚡ **Optimized queries** that avoid the N+1 problem
- 🔎 **Advanced ORM lookups** using `Q` objects and `F` expressions
- 🌐 **RESTful JSON API** with the correct HTTP status codes (200, 201, 204, 400, 404)
- 🎯 **Filtering, search and ordering** on the events endpoint
- ✅ **Validation** for negative prices and invalid capacity
- 🧪 **Automated tests** and a ready-made **Postman collection**

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **Framework:** Django 5.x
- **API:** Django REST Framework
- **Filtering:** django-filter
- **Database:** SQLite (development)
- **Testing:** Django TestCase and Postman

---

## 📁 Project Structure

```
eventhub/
├── manage.py
├── requirements.txt
├── README.md
├── EventHub_API_Tests.postman_collection.json
│
├── config/                  # Project settings and root URLs
│   ├── settings.py
│   └── urls.py
│
├── accounts/                # Custom email-based user
│   ├── models.py            # CustomUser + CustomUserManager
│   └── admin.py
│
└── events/                  # Events, categories and the API
    ├── models.py            # Category, Event, EventQuerySet
    ├── serializers.py       # DRF serializers + validation
    ├── views.py             # ViewSets (CRUD)
    ├── filters.py           # django-filter FilterSet
    ├── urls.py              # Router for /api/
    └── tests.py             # Automated tests
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/RexX0Dora1005/Eventhub.git
cd Eventhub
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up the database
```bash
python manage.py migrate
```

### 5. Create an admin account
You log in with an **email**, not a username.
```bash
python manage.py createsuperuser
```

### 6. Run the server
```bash
python manage.py runserver
```

Then open:

| URL | What you get |
|---|---|
| `http://127.0.0.1:8000/admin/` | Django admin (add categories and events here) |
| `http://127.0.0.1:8000/api/` | API root |
| `http://127.0.0.1:8000/api/events/` | Events endpoint |
| `http://127.0.0.1:8000/api/categories/` | Categories endpoint |

> 💡 **Tip:** Add a category (for example slug `webdev`) in the admin before creating events through the API.

---

## 🔌 API Endpoints

| Method | Endpoint | Description | Auth | Success |
|---|---|---|---|---|
| `GET` | `/api/events/` | List all events | No | `200 OK` |
| `POST` | `/api/events/` | Create an event | Yes | `201 Created` |
| `GET` | `/api/events/<id>/` | Get one event | No | `200 OK` |
| `PUT` / `PATCH` | `/api/events/<id>/` | Update an event | Yes | `200 OK` |
| `DELETE` | `/api/events/<id>/` | Delete an event | Yes | `204 No Content` |
| `GET` | `/api/categories/` | List categories | No | `200 OK` |

**Error responses:** `400 Bad Request` for invalid data, `404 Not Found` for a missing event, `403 Forbidden` for write requests without login.

### 🎯 Filtering, search and ordering

```
GET /api/events/?category=webdev
GET /api/events/?min_price=10&max_price=50
GET /api/events/?search=django
GET /api/events/?ordering=price
GET /api/events/?ordering=-start_date
```

| Parameter | Description |
|---|---|
| `category` | Filter by category slug |
| `min_price` / `max_price` | Price range |
| `is_active` | Filter active or inactive events |
| `search` | Search in the title and description |
| `ordering` | Sort by `price` or `start_date` (use `-` to reverse) |

### 📝 Example: create an event

**Request**
```http
POST /api/events/
Authorization: Basic <email:password>
Content-Type: application/json
```
```json
{
  "title": "Django Workshop",
  "description": "Hands-on backend",
  "category": 1,
  "price": "30.00",
  "max_capacity": 50,
  "start_date": "2026-12-25T10:00:00Z"
}
```

**Response** `201 Created`
```json
{
  "id": 1,
  "title": "Django Workshop",
  "description": "Hands-on backend",
  "price": "30.00",
  "max_capacity": 50,
  "start_date": "2026-12-25T10:00:00Z",
  "is_active": true,
  "category": 1,
  "category_detail": { "id": 1, "name": "Web Development", "slug": "webdev" },
  "organizer": 1,
  "organizer_detail": { "id": 1, "email": "you@example.com", "first_name": "", "last_name": "" },
  "attendee_count": 0
}
```

---

## ⚡ ORM Performance and Queries

All custom queries live in `EventQuerySet` in `events/models.py`.

### Fixing the N+1 problem
```python
Event.objects.active_with_details()
```
- `select_related("category", "organizer")` joins the foreign keys in **one query**
- `prefetch_related("attendees")` loads the many-to-many data in **one extra query**

Without these, Django runs 1 query plus several more **for every event**. With them, the whole list needs only **2 queries**.

### Q object: price under $50 OR webdev category
```python
Event.objects.cheap_or_webdev()
# Q(price__lt=50) | Q(category__slug="webdev")
```

### F expression: attendees above capacity
```python
Event.objects.overbooked()
# annotate(attendee_count=Count("attendees"))
#   .filter(attendee_count__gt=F("max_capacity"))
```

Try them in the shell:
```bash
python manage.py shell
```
```python
from events.models import Event
Event.objects.cheap_or_webdev()
Event.objects.overbooked()
```

---

## 🧪 Testing

### Automated tests
```bash
python manage.py test
```

The tests check:
- ✅ Email login works
- ✅ The `Q` lookup returns the right events
- ✅ The `F` lookup finds overbooked events
- ✅ The list query uses only 2 database queries (no N+1)
- ✅ The CRUD endpoints return the correct status codes

### Postman
Import `EventHub_API_Tests.postman_collection.json` into Postman and set these collection variables:

| Variable | Value |
|---|---|
| `base_url` | `http://127.0.0.1:8000` |
| `email` | your admin email |
| `password` | your admin password |
| `category_id` | the id of an existing category |

Run the 8 requests in order:

| # | Request | Expected |
|---|---|---|
| 1 | GET list events | `200` |
| 2 | POST create event | `201` |
| 3 | POST invalid price | `400` |
| 4 | PATCH update event | `200` |
| 5 | GET event not found | `404` |
| 6 | GET filter by category | `200` |
| 7 | GET filter by price | `200` |
| 8 | DELETE event | `204` |

---

## 🔒 Permissions

- **Read** (`GET`): open to everyone
- **Write** (`POST`, `PUT`, `PATCH`, `DELETE`): logged-in users only
- The organizer is set automatically from the logged-in user when an event is created

---

## 👤 Author

**Rex**
Kasem Bundit University
DTI412: Special Topic in Application Development (Backend with Django)

🔗 [github.com/RexX0Dora1005/Eventhub](https://github.com/RexX0Dora1005/Eventhub)

---

<div align="center">

Made with ❤️ using Django and DRF

</div>
