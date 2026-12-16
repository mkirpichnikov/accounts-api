from functools import wraps

from flask import current_app, g, jsonify, request

from authsdk import AuthError, has_scope, verify_token


def require_token(scope=None):
    """Verify the bearer token, check `scope` if given, and set `g.claims`."""

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            if not header.startswith("Bearer "):
                return jsonify(error="missing token"), 401
            try:
                claims = verify_token(current_app.config["AUTH_SECRET"], header[len("Bearer "):])
            except AuthError as exc:
                return jsonify(error=str(exc)), 401
            if scope and not has_scope(claims, scope):
                return jsonify(error="forbidden"), 403
            g.claims = claims
            return view(*args, **kwargs)

        return wrapper

    return decorator
