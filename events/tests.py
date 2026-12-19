from decimal import Decimal
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import CustomUser
from .models import Category, Event


class EventHubTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(email="a@x.com", password="pass12345")
        self.web = Category.objects.create(name="Web Dev", slug="webdev")
        self.ai = Category.objects.create(name="AI", slug="ai")
        now = timezone.now()
        self.e1 = Event.objects.create(title="Cheap AI", category=self.ai, organizer=self.user,
                                       price=Decimal("20"), max_capacity=1, start_date=now)
        self.e2 = Event.objects.create(title="Pricey Web", category=self.web, organizer=self.user,
                                       price=Decimal("200"), max_capacity=10, start_date=now)
        self.e3 = Event.objects.create(title="Pricey AI", category=self.ai, organizer=self.user,
                                       price=Decimal("200"), max_capacity=10, start_date=now)
        u2 = CustomUser.objects.create_user(email="b@x.com", password="pass12345")
        self.e1.attendees.add(self.user, u2)  # 2 > capacity 1

    def test_email_login(self):
        self.assertTrue(self.client.login(email="a@x.com", password="pass12345"))

    def test_q_lookup(self):
        titles = set(Event.objects.cheap_or_webdev().values_list("title", flat=True))
        self.assertEqual(titles, {"Cheap AI", "Pricey Web"})

    def test_overbooked(self):
        self.assertEqual(list(Event.objects.overbooked()), [self.e1])

    def test_no_n_plus_one(self):
        with self.assertNumQueries(2):  # events+JOINs, then attendees
            for e in Event.objects.active_with_details():
                _ = e.category.name, e.organizer.email, [a.email for a in e.attendees.all()]

    def test_api_crud_status_codes(self):
        c = APIClient()
        self.assertEqual(c.get("/api/events/").status_code, 200)
        self.assertEqual(c.post("/api/events/", {}).status_code, 403)  # not logged in
        c.force_authenticate(self.user)
        payload = {"title": "New", "category": self.web.id, "price": "10.00",
                   "max_capacity": 5, "start_date": "2026-12-25T10:00:00Z"}
        r = c.post("/api/events/", payload, format="json")
        self.assertEqual(r.status_code, 201)
        pk = r.data["id"]
        self.assertEqual(c.patch(f"/api/events/{pk}/", {"price": "15.00"}, format="json").status_code, 200)
        self.assertEqual(c.post("/api/events/", {**payload, "price": "-1"}, format="json").status_code, 400)
        self.assertEqual(c.get("/api/events/9999/").status_code, 404)
        self.assertEqual(c.delete(f"/api/events/{pk}/").status_code, 204)
        self.assertEqual(c.get("/api/events/?category=webdev").status_code, 200)
        with self.assertNumQueries(2):  # events+JOINs, attendees prefetch
            c.get("/api/events/")
