import uuid
from datetime import datetime

from django.db import models
from django.utils import timezone


class Vendor(models.Model):
    """Represents a vendor/stall at the night market."""

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    average_service_time = models.PositiveIntegerField(
        default=3, help_text="Average service time in minutes"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def queue_count(self):
        """Returns current number of people in queue."""
        return self.queue_tickets.filter(status__in=["waiting", "called"]).count()

    @property
    def active_tickets(self):
        """Returns active tickets (waiting or called)."""
        return self.queue_tickets.filter(status__in=["waiting", "called"]).order_by(
            "position"
        )

    @property
    def next_position(self):
        """Returns the next position number for a new ticket."""
        last_ticket = self.queue_tickets.order_by("-position").first()
        return (last_ticket.position + 1) if last_ticket else 1

    @property
    def currently_serving(self):
        """Returns the ticket currently being served (called status)."""
        return self.queue_tickets.filter(status="called").first()


class QueueTicket(models.Model):
    """Represents a queue ticket for a vendor."""

    STATUS_CHOICES = [
        ("waiting", "Waiting in Queue"),
        ("called", "Now Serving"),
        ("served", "Served"),
        ("cancelled", "Cancelled"),
        ("no_show", "No Show"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vendor = models.ForeignKey(
        Vendor, on_delete=models.CASCADE, related_name="queue_tickets"
    )
    position = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="waiting")
    customer_name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    called_at = models.DateTimeField(null=True, blank=True)
    served_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["position"]
        unique_together = ["vendor", "position"]

    def __str__(self):
        return f"Ticket #{self.position} for {self.vendor.name}"

    def save(self, *args, **kwargs):
        """Override save to create log entries and set timestamps."""
        old_status = None
        if self.pk:
            try:
                old_status = QueueTicket.objects.get(pk=self.pk).status
            except QueueTicket.DoesNotExist:
                old_status = None

        # Set timestamps based on status changes
        if self.status == "called" and old_status != "called":
            self.called_at = timezone.now()
        elif self.status == "served" and old_status != "served":
            self.served_at = timezone.now()

        super().save(*args, **kwargs)

        # Create log entry if status changed
        if old_status and old_status != self.status:
            TicketLog.objects.create(
                ticket=self,
                old_status=old_status,
                new_status=self.status,
                action=f"Status changed from {old_status} to {self.status}",
            )

    @property
    def estimated_wait_time(self):
        """Estimate wait time based on queue position and service times."""
        ahead_count = QueueTicket.objects.filter(
            vendor=self.vendor, position__lt=self.position, status="waiting"
        ).count()
        return ahead_count * self.vendor.average_service_time

    @property
    def queue_position_ahead(self):
        """Returns how many people are ahead in queue."""
        return QueueTicket.objects.filter(
            vendor=self.vendor,
            position__lt=self.position,
            status__in=["waiting", "called"],
        ).count()

    @property
    def status_display_color(self):
        """Returns CSS color for status display."""
        colors = {
            "waiting": "text-blue-600",
            "called": "text-green-600",
            "served": "text-gray-600",
            "cancelled": "text-red-600",
            "no_show": "text-orange-600",
        }
        return colors.get(self.status, "text-gray-600")


class TicketLog(models.Model):
    """Tracks all status changes and events for tickets."""

    ticket = models.ForeignKey(
        QueueTicket, on_delete=models.CASCADE, related_name="logs"
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20)
    action = models.CharField(max_length=200)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.ticket} - {self.action} at {self.timestamp}"
