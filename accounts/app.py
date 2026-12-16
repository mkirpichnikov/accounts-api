import os

from flask import Flask, g, jsonify, request

from accounts.auth import require_token


def create_app(secret=None):
    app = Flask(__name__)
    app.config["AUTH_SECRET"] = secret or os.environ.get("AUTH_SECRET", "dev-secret")
    accounts = {}

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/me")
    @require_token()
    def me():
        return jsonify(
            subject=g.claims["sub"],
            tenant=g.claims["tenant"],
            scopes=sorted(g.claims["scopes"].split()),
        )

    @app.get("/accounts/<account_id>")
    @require_token("accounts:read")
    def get_account(account_id):
        account = accounts.get((g.claims["tenant"], account_id))
        if account is None:
            return jsonify(error="not found"), 404
        return jsonify(account)

    @app.put("/accounts/<account_id>")
    @require_token("accounts:write")
    def put_account(account_id):
        data = request.get_json(silent=True) or {}
        if not data.get("name"):
            return jsonify(error="name is required"), 400
        account = {
            "id": account_id,
            "name": data["name"],
            "tenant": g.claims["tenant"],
            "updated_by": g.claims["sub"],
        }
        accounts[(g.claims["tenant"], account_id)] = account
        return jsonify(account)

    return app
