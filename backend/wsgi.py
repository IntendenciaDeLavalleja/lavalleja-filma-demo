import os
from app import create_app


class CorsMiddleware:
    def __init__(self, app, allowed_origins, allowed_headers, allowed_methods):
        self.app = app
        self.allowed_origins = set(allowed_origins)
        self.allowed_headers = allowed_headers
        self.allowed_methods = allowed_methods

    def __call__(self, environ, start_response):
        origin = environ.get('HTTP_ORIGIN')

        def cors_start_response(status, headers, exc_info=None):
            header_items = list(headers)
            if origin and origin in self.allowed_origins:
                header_items.append(('Access-Control-Allow-Origin', origin))
                header_items.append(
                    ('Access-Control-Allow-Credentials', 'true')
                )
                header_items.append(
                    ('Access-Control-Allow-Headers', self.allowed_headers)
                )
                header_items.append(
                    ('Access-Control-Allow-Methods', self.allowed_methods)
                )
                header_items.append(('Vary', 'Origin'))
            return start_response(status, header_items, exc_info)

        return self.app(environ, cors_start_response)


app = create_app()
app.wsgi_app = CorsMiddleware(
    app.wsgi_app,
    app.config.get('CORS_ALLOWED_ORIGINS', []),
    ', '.join(app.config.get('CORS_ALLOW_HEADERS', ())),
    ', '.join(app.config.get('CORS_METHODS', ())),
)

if __name__ == "__main__":
    host = os.environ.get('FLASK_RUN_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_RUN_PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '1') == '1'

    app.run(host=host, port=port, debug=debug, use_reloader=False)
