"""
AI-powered insights view.

POST /api/ai-insights/

Calls the service layer (analytics.services.ai_insights.generate_insights)
which gathers anonymised aggregate data for the company and forwards it to
Google Gemini. No individual user data is exposed.
"""

from datetime import date

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .mixins import CompanyResolveMixin


class AIInsightsView(CompanyResolveMixin, APIView):
    """
    POST /api/ai-insights/
    Generate AI-powered wellness insights for the authenticated company.

    All data sent to the LLM is anonymised and aggregate-only.
    Every metric independently enforces the >=20 entry threshold.
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        from analytics.services.ai_insights import generate_insights

        company = self._resolve_company(request)
        if not company:
            return Response(
                {"error": "Company context required."},
                status=status.HTTP_403_FORBIDDEN,
            )

        start_date = request.data.get("start_date")
        end_date = request.data.get("end_date")
        prompt_type = request.data.get("prompt_type", "overview")
        user_message = request.data.get("user_message")
        focus_metric = request.data.get("metric_key")

        try:
            start = date.fromisoformat(start_date) if start_date else None
            end = date.fromisoformat(end_date) if end_date else None
        except (ValueError, TypeError):
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = generate_insights(
                company, start, end,
                prompt_type=prompt_type,
                user_message=user_message,
                focus_metric=focus_metric,
            )
        except Exception as e:
            return Response(
                {"error": f"Insight generation failed: {str(e)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(result)
