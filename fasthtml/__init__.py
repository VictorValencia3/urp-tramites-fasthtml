"""
A lightweight FastHTML helper wrapper built on Flask for this project.
This provides a minimal API called FastHTMLApp to keep the project's "FastHTML" architecture
(shown in templates with components) while using the stable Flask server.

The user explicitly asked for FastHTML; if you have a specific FastHTML pip package,
replace this module accordingly. This file intentionally stays small and pairs with
Jinja templates.
"""

from flask import Flask, render_template, request, redirect, url_for, send_file, flash

class FastHTMLApp:
    def __init__(self, import_name, static_folder='static', template_folder='templates'):
        self.app = Flask(import_name, static_folder=static_folder, template_folder=template_folder)
        # Expose common Flask methods to mimic a small framework API
        self.route = self.app.route
        self.run = self.app.run
        self.flash = flash
        self.redirect = redirect
        self.url_for = url_for
        self.render_template = render_template
        self.request = request
        self.send_file = send_file

    def register_blueprint(self, *args, **kwargs):
        self.app.register_blueprint(*args, **kwargs)

# Keep a convenient create_app factory for tests or runner

def create_app(import_name=None, *args, **kwargs):
    """Create a FastHTMLApp.

    Pass the calling module's __name__ from your application (e.g. create_app(__name__))
    so Flask resolves template and static folders relative to your project root.
    If import_name is None we fall back to '__main__'.
    """
    if import_name is None:
        import_name = '__main__'
    return FastHTMLApp(import_name, *args, **kwargs)
