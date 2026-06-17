from flask import Blueprint
from . import blog, admin, astro, pages

def register_routes(app):
    app.register_blueprint(blog.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(astro.bp)
    app.register_blueprint(pages.bp)