"""Fictitious API of the library example."""
from flask import Flask

from api import routes

app = Flask("library")
app.register_blueprint(routes.bp)
