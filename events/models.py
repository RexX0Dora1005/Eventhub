from django.conf import settings
from django.db import models
from django.db.models import Count, F, Q


class EventQuerySet(models.QuerySet):
    def active_with_details(self):
        """Task 3a: fixes N+1 -> 1 JOIN query for FKs + 1 extra query for attendees."""
        return (
            self.filter(is_active=True)
            .select_related("category", "organizer")       # FK / one-to-one -> JOIN
            .prefetch_related("attendees")                  # M2M -> second query
        )

    def cheap_or_webdev(self):
        """Task 3b: price < 50 OR category slug = 'webdev'."""
        return self.filter(Q(price__lt=50) | Q(category__slug="webdev"))

    def overbooked(self):
        """Task 3c: registered attendees exceed max_capacity (Count vs F)."""
        return self.annotate(attendee_count=Count("attendees")).filter(
            attendee_count__gt=F("max_capacity")
        )


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="events")
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organized_events"
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="attending_events", blank=True
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_capacity = models.PositiveIntegerField(default=100)
    start_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ["start_date"]

    def __str__(self):
        return self.title
