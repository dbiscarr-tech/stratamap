"""Reads the user from a request header. Token validation is not part of this repository."""
from flask import request


def current_user() -> int:
    return int(request.headers["X-User-Id"])
