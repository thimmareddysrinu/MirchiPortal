# APPS/core/middleware.py
import time
import logging
from django.db import connection, reset_queries
from django.conf import settings

logger = logging.getLogger("db_queries")

class QueryCountMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not settings.DEBUG:
            return self.get_response(request)

        reset_queries()
        start = time.time()
        response = self.get_response(request)
        duration = time.time() - start

        queries = connection.queries
        total_queries = len(queries)
        total_db_time = sum(float(q["time"]) for q in queries)

        view_name = getattr(request.resolver_match, "view_name", "unknown") if request.resolver_match else "unknown"

        logger.info(
            f"[{request.method}] {request.path} (view: {view_name}) → "
            f"{total_queries} queries | {total_db_time:.3f}s in DB | {duration:.3f}s total"
        )

        if total_queries > 20:
            logger.warning(f"⚠️ HIGH QUERY COUNT on {request.path}: {total_queries} queries")

        return response