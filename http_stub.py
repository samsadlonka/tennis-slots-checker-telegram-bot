#!/usr/bin/env python3
"""Простой HTTP сервер-заглушка для health check."""

from http.server import HTTPServer, BaseHTTPRequestHandler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StubHandler(BaseHTTPRequestHandler):
    """Минимальный обработчик для заглушки."""
    
    def do_GET(self):
        """Возвращает Hello World."""
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'Hello World')
    
    def log_message(self, format, *args):
        """Отключаем verbose логирование."""
        pass


def main():
    """Запуск HTTP сервера."""
    port = 8080
    server = HTTPServer(('0.0.0.0', port), StubHandler)
    logger.info(f"HTTP stub server started on port {port}")
    server.serve_forever()


if __name__ == "__main__":
    main()

