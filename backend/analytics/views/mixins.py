"""
Shared mixins and utilities used across analytics views.

These were previously duplicated verbatim in almost every view class in views.py.
Centralising them here means a single change propagates everywhere.
"""

from datetime import datetime

from django.core import signing

from analytics.models import Company


class CompanyResolveMixin:
    """
    Resolves the Company for an incoming request.

    Priority:
      1. Signed token in the Authorization header (used by the embedded
         dashboard iframe that cannot carry a session cookie).
      2. request.user.company (standard DRF token / session auth).

    Returns None when neither applies — callers decide how to handle the
    anonymous / cross-company case.
    """

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass

        if hasattr(request.user, "company"):
            return request.user.company

        return None


class ParseDateMixin:
    """
    Provides a consistent _parse_date helper used across all chart/stats views.
    Raises ValueError with a human-readable message on bad input.
    """

    @staticmethod
    def _parse_date(value: str, name: str = "date"):
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValueError(
                f"'{name}' must be a date in YYYY-MM-DD format, got: {value!r}")
