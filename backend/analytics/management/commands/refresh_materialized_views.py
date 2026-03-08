from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Refresh materialized views for analytics dashboard'

    def handle(self, *args, **options):
        """Refresh all materialized views used in the analytics dashboard."""
        with connection.cursor() as cursor:
            try:
                self.stdout.write("Refreshing materialized view: mv_daily_company_wellness...")
                cursor.execute("REFRESH MATERIALIZED VIEW CONCURRENTLY mv_daily_company_wellness;")
                self.stdout.write(self.style.SUCCESS("✓ Successfully refreshed mv_daily_company_wellness"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"✗ Failed to refresh mv_daily_company_wellness: {str(e)}"))

        self.stdout.write(self.style.SUCCESS("\nAll materialized views have been refreshed."))
