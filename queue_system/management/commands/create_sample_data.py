from django.core.management.base import BaseCommand
from queue_system.models import QueueTicket, Vendor


class Command(BaseCommand):
    help = "Create sample vendors and queue data for testing"

    def handle(self, *args, **options):
        # Create sample vendors
        vendors_data = [
            {
                "name": "Mama Chen's Dumplings",
                "description": "Authentic handmade dumplings with various fillings",
            },
            {
                "name": "Satay King",
                "description": "Grilled skewers with spicy peanut sauce",
            },
            {
                "name": "Fresh Spring Rolls",
                "description": "Healthy Vietnamese spring rolls with herbs",
            },
            {
                "name": "BBQ Pork Bun House",
                "description": "Steamed and baked Chinese buns",
            },
            {
                "name": "Mango Sticky Rice",
                "description": "Traditional Thai dessert with coconut milk",
            },
        ]

        self.stdout.write("Creating sample vendors...")

        for vendor_data in vendors_data:
            vendor, created = Vendor.objects.get_or_create(
                name=vendor_data["name"],
                defaults={"description": vendor_data["description"]},
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f"Created vendor: {vendor.name}"))
            else:
                self.stdout.write(f"Vendor already exists: {vendor.name}")

        # Add some sample queue tickets for demonstration
        first_vendor = Vendor.objects.first()
        if first_vendor:
            self.stdout.write("Adding sample queue tickets...")

            sample_customers = ["Alice Johnson", "Bob Smith", "Charlie Brown"]

            for i, customer_name in enumerate(sample_customers, 1):
                ticket, created = QueueTicket.objects.get_or_create(
                    vendor=first_vendor,
                    position=i,
                    defaults={"customer_name": customer_name},
                )

                if created:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Created ticket #{ticket.position} for {customer_name}"
                        )
                    )

        self.stdout.write(self.style.SUCCESS("Sample data creation completed!"))
