from django.contrib import admin

from .models import QueueTicket, Vendor


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ["name", "queue_count", "is_active", "created_at"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["name"]
    readonly_fields = ["created_at"]


@admin.register(QueueTicket)
class QueueTicketAdmin(admin.ModelAdmin):
    list_display = ["id", "vendor", "position", "status", "customer_name", "created_at"]
    list_filter = ["status", "vendor", "created_at"]
    search_fields = ["customer_name", "vendor__name"]
    readonly_fields = ["id", "created_at", "updated_at"]
    ordering = ["vendor", "position"]
