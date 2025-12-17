from rest_framework import serializers

from .models import QueueTicket, TicketLog, Vendor


class VendorSerializer(serializers.ModelSerializer):
    queue_count = serializers.ReadOnlyField()
    currently_serving = serializers.SerializerMethodField()

    class Meta:
        model = Vendor
        fields = [
            "id",
            "name",
            "description",
            "is_active",
            "queue_count",
            "average_service_time",
            "currently_serving",
        ]

    def get_currently_serving(self, obj):
        serving = obj.currently_serving
        if serving:
            return {
                "id": str(serving.id),
                "position": serving.position,
                "customer_name": serving.customer_name,
            }
        return None


class QueueTicketSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source="vendor.name", read_only=True)
    estimated_wait_time = serializers.ReadOnlyField()
    queue_position_ahead = serializers.ReadOnlyField()
    status_display_color = serializers.ReadOnlyField()
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = QueueTicket
        fields = [
            "id",
            "vendor",
            "vendor_name",
            "position",
            "status",
            "status_display",
            "status_display_color",
            "customer_name",
            "estimated_wait_time",
            "queue_position_ahead",
            "created_at",
            "updated_at",
            "called_at",
            "served_at",
        ]
        read_only_fields = ["id", "position", "created_at", "updated_at"]


class TicketLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketLog
        fields = ["id", "timestamp", "old_status", "new_status", "action", "notes"]


class CreateTicketSerializer(serializers.Serializer):
    vendor_id = serializers.IntegerField()
    customer_name = serializers.CharField(max_length=100, required=False)

    def validate_vendor_id(self, value):
        try:
            vendor = Vendor.objects.get(id=value)
            if not vendor.is_active:
                raise serializers.ValidationError("This vendor is not active")
        except Vendor.DoesNotExist:
            raise serializers.ValidationError("Vendor does not exist")
        return value
