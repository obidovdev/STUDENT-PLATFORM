import csv
from pathlib import Path
from django.core.management.base import BaseCommand
from django.db import transaction
from users.models import CustomUser


class Command(BaseCommand):
    help = "Import up to N students from CSV file"

    def add_arguments(self, parser):
        parser.add_argument("csv_path", type=str)
        parser.add_argument("--password", type=str, default="Acharyauz12")
        parser.add_argument("--limit", type=int, default=30)

    @transaction.atomic
    def handle(self, *args, **options):
        csv_path = Path(options["csv_path"])
        default_password = options["password"]
        limit = options["limit"]

        if not csv_path.exists():
            self.stderr.write(self.style.ERROR(f"File not found: {csv_path}"))
            return

        created_count = 0
        skipped_count = 0

        with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if limit > 0 and created_count >= limit:
                    break

                username = (row.get("username") or "").strip()
                email = (row.get("email") or "").strip().lower()
                full_name = " ".join((row.get("full_name") or "").split())

                if not username or not email:
                    skipped_count += 1
                    continue

                if CustomUser.objects.filter(username=username).exists() or CustomUser.objects.filter(email=email).exists():
                    skipped_count += 1
                    continue

                parts = full_name.split(" ", 1)
                first_name = parts[0] if len(parts) > 0 else ""
                last_name = parts[1] if len(parts) > 1 else ""

                user = CustomUser(
                    username=username,
                    email=email,
                    first_name=first_name[:50],
                    last_name=last_name[:50],
                    role="student",
                    is_active=True,
                )
                user.set_password(default_password)
                user.save()
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Created: {created_count}, Skipped: {skipped_count}")
        )