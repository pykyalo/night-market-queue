from django.urls import path

from . import views

app_name = "queue_system"

urlpatterns = [
    # Web views
    path("", views.home, name="home"),
    path("status/<uuid:ticket_id>/", views.queue_status, name="status"),
    # API endpoints
    path("api/vendors/", views.VendorListView.as_view(), name="vendor-list"),
    path("api/join/", views.join_queue, name="join-queue"),
    path(
        "api/ticket/<uuid:pk>/",
        views.QueueTicketDetailView.as_view(),
        name="ticket-detail",
    ),
    path("api/vendor/<int:vendor_id>/queue/", views.vendor_queue, name="vendor-queue"),
    # Enhanced API endpoints for live board
    path("api/live-board/", views.live_board, name="live-board"),
    path(
        "api/ticket/<uuid:ticket_id>/update-status/",
        views.update_ticket_status,
        name="update-ticket-status",
    ),
    path("api/ticket/<uuid:ticket_id>/logs/", views.ticket_logs, name="ticket-logs"),
    path(
        "api/vendor/<int:vendor_id>/call-next/",
        views.call_next_ticket,
        name="call-next-ticket",
    ),
]
