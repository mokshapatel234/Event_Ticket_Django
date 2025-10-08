from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = (
        ('organizer', 'Organizer'),
        ('attendee', 'Attendee'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='attendee')
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.username} ({self.role})"


class Event(models.Model):
    organizer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='organized_events')
    title = models.CharField(max_length=150)
    description = models.TextField()
    date = models.DateTimeField()
    location = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class TicketType(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='ticket_types')
    name = models.CharField(max_length=50)  # Early Bird, Regular, VIP
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)
    remaining = models.PositiveIntegerField(default=0)

    @property
    def sold(self):
        return self.quantity - self.remaining

    def __str__(self):
        return f"{self.name} - {self.event.title}"



class Booking(models.Model):
    attendee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    booked_at = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.attendee.username} - {self.event.title}"


class BookingItem(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='items')
    ticket_type = models.ForeignKey(TicketType, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def save(self, *args, **kwargs):
        if self.quantity > self.ticket_type.remaining:
            raise ValidationError(f"Not enough tickets for {self.ticket_type.name}.")
        self.subtotal = self.ticket_type.price * self.quantity
        with transaction.atomic():
            self.ticket_type.remaining -= self.quantity
            self.ticket_type.save()
            super().save(*args, **kwargs)