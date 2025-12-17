from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import QueueTicket, TicketLog, Vendor
from .serializers import (
    CreateTicketSerializer,
    QueueTicketSerializer,
    TicketLogSerializer,
    VendorSerializer,
)


def home(request):
    """Home page with vendor selection."""
    vendors = Vendor.objects.filter(is_active=True)
    return render(request, "queue_system/home.html", {"vendors": vendors})


def queue_status(request, ticket_id):
    """View to check queue status by ticket ID."""
    ticket = get_object_or_404(QueueTicket, id=ticket_id)
    return render(request, "queue_system/status.html", {"ticket": ticket})


class VendorListView(generics.ListAPIView):
    """API endpoint to list all active vendors."""

    queryset = Vendor.objects.filter(is_active=True)
    serializer_class = VendorSerializer


class QueueTicketDetailView(generics.RetrieveAPIView):
    """API endpoint to get ticket details by ID."""

    queryset = QueueTicket.objects.all()
    serializer_class = QueueTicketSerializer


@api_view(["POST"])
def join_queue(request):
    """API endpoint to join a vendor's queue."""
    serializer = CreateTicketSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    vendor_id = serializer.validated_data["vendor_id"]
    customer_name = serializer.validated_data.get("customer_name", "")

    try:
        with transaction.atomic():
            vendor = Vendor.objects.get(id=vendor_id)
            position = vendor.next_position

            ticket = QueueTicket.objects.create(
                vendor=vendor, position=position, customer_name=customer_name
            )

            response_serializer = QueueTicketSerializer(ticket)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    except Vendor.DoesNotExist:
        return Response({"error": "Vendor not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response(
            {"error": "Failed to create ticket"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET"])
def vendor_queue(request, vendor_id):
    """API endpoint to get current queue for a vendor."""
    try:
        vendor = Vendor.objects.get(id=vendor_id)
        tickets = QueueTicket.objects.filter(
            vendor=vendor, status__in=["waiting", "called"]
        ).order_by("position")

        serializer = QueueTicketSerializer(tickets, many=True)
        return Response(
            {"vendor": VendorSerializer(vendor).data, "queue": serializer.data}
        )

    except Vendor.DoesNotExist:
        return Response({"error": "Vendor not found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
def live_board(request):
    """API endpoint for live board - all active tickets across vendors."""
    active_tickets = (
        QueueTicket.objects.filter(status__in=["waiting", "called"])
        .select_related("vendor")
        .order_by("vendor__name", "position")
    )

    serializer = QueueTicketSerializer(active_tickets, many=True)
    return Response({"active_tickets": serializer.data})


@api_view(["POST"])
def update_ticket_status(request, ticket_id):
    """API endpoint to update ticket status (for admin/simulation)."""
    try:
        ticket = QueueTicket.objects.get(id=ticket_id)
        new_status = request.data.get("status")
        notes = request.data.get("notes", "")

        if new_status not in [choice[0] for choice in QueueTicket.STATUS_CHOICES]:
            return Response(
                {"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST
            )

        old_status = ticket.status
        ticket.status = new_status
        ticket.save()

        # Create manual log entry with notes
        if notes:
            TicketLog.objects.create(
                ticket=ticket,
                old_status=old_status,
                new_status=new_status,
                action=f"Status manually changed to {new_status}",
                notes=notes,
            )

        serializer = QueueTicketSerializer(ticket)
        return Response(serializer.data)

    except QueueTicket.DoesNotExist:
        return Response({"error": "Ticket not found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
def ticket_logs(request, ticket_id):
    """API endpoint to get ticket log history."""
    try:
        ticket = QueueTicket.objects.get(id=ticket_id)
        logs = TicketLog.objects.filter(ticket=ticket).order_by("-timestamp")
        serializer = TicketLogSerializer(logs, many=True)
        return Response({"logs": serializer.data})

    except QueueTicket.DoesNotExist:
        return Response({"error": "Ticket not found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["POST"])
def call_next_ticket(request, vendor_id):
    """API endpoint to call the next ticket in queue."""
    try:
        vendor = Vendor.objects.get(id=vendor_id)

        # Mark current called ticket as served if exists
        current_serving = vendor.currently_serving
        if current_serving:
            current_serving.status = "served"
            current_serving.save()

        # Call next waiting ticket
        next_ticket = (
            QueueTicket.objects.filter(vendor=vendor, status="waiting")
            .order_by("position")
            .first()
        )

        if next_ticket:
            next_ticket.status = "called"
            next_ticket.save()

            serializer = QueueTicketSerializer(next_ticket)
            return Response(
                {
                    "called_ticket": serializer.data,
                    "message": f"Now calling ticket #{next_ticket.position}",
                }
            )
        else:
            return Response({"message": "No tickets waiting in queue"})

    except Vendor.DoesNotExist:
        return Response({"error": "Vendor not found"}, status=status.HTTP_404_NOT_FOUND)
