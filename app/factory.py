"""app/factory.py

This module contains the create_app function for flask.
This is used both by flask and celery worker.
"""

from flask import Flask
from app.extensions import db


def create_app(app_name):
    """Initialize flask.

    Create a flask application instance along with app configuration.
    """
    app = Flask(app_name)
    app.config.from_object("config.settings")

    """Initialize extensions.
    """
    db.init_app(app)

    return app
