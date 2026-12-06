import json
import logging
import time
from contextlib import contextmanager
from logging.handlers import RotatingFileHandler
from pathlib import Path

from starlette.middleware.base import BaseHTTPMiddleware


@contextmanager
def request_logger(log_dir):
    path = Path(log_dir) / 'requests.jsonl'
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(path, maxBytes=10 * 1024 * 1024, backupCount=3,
                                  encoding='utf-8', delay=True)
    logger = logging.Logger(__name__)
    logger.addHandler(handler)
    try:
        yield logger
    finally:
        handler.close()


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        endpoint = request.url.path
        if endpoint == '/health':
            return await call_next(request)

        start_time = time.monotonic()
        response = await call_next(request)
        log_entry = {
            'timestamp': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            'endpoint': endpoint,
            'status': response.status_code,
            'duration_ms': round((time.monotonic() - start_time) * 1000, 2),
        }
        request.app.state.request_logger.info(json.dumps(log_entry))
        return response
