# accounts-api

A small HTTP service that stores customer accounts per tenant. Callers authenticate with a bearer token issued by the shared `authsdk` library.

| Route | Scope |
| --- | --- |
| `GET /health` | none |
| `GET /me` | any valid token |
| `GET /accounts/<id>` | `accounts:read` |
| `PUT /accounts/<id>` | `accounts:write` |

Accounts are only visible to tokens from the same tenant.

## Run

```
pip install -r requirements.txt
AUTH_SECRET=dev-secret flask --app accounts.app:create_app run
```

## Test

```
pytest -q
```
