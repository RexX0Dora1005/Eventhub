from rest_framework import serializers
from accounts.models import CustomUser
from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class OrganizerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["id", "email", "first_name", "last_name"]


class EventSerializer(serializers.ModelSerializer):
    # read: nested objects, write: send ids
    category_detail = CategorySerializer(source="category", read_only=True)
    organizer_detail = OrganizerSerializer(source="organizer", read_only=True)
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "price", "max_capacity", "start_date", "is_active",
            "category", "category_detail", "organizer", "organizer_detail", "attendee_count",
        ]
        read_only_fields = ["organizer"]

    def get_attendee_count(self, obj):
        # uses prefetched data, so no extra query per event
        return len(obj.attendees.all())

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("Capacity must be at least 1.")
        return value
