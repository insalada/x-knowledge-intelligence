# API Endpoints

> Update this file every time an endpoint is added, modified, or removed.

## Public

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/posts` | List posts from Qdrant. Query params: `limit` (1–100, default 20) |

## Auth

| Method | Route | Description |
|--------|-------|-------------|
| `POST` | `/auth/token` | Login. Body: `username`, `password` (form data). Returns JWT bearer token |

## Accounts — requires ADMIN role

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/accounts` | List all X accounts to scrape |
| `POST` | `/accounts` | Create a new X account. Body: `username`, `display_name?`, `active?` |
| `GET` | `/accounts/{id}` | Get a single X account by ID |
| `PATCH` | `/accounts/{id}` | Update `display_name` and/or `active` |
| `DELETE` | `/accounts/{id}` | Delete an X account |

## Users — requires ADMIN role

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/users` | List all users |
| `POST` | `/users` | Create a user. Body: `username`, `email`, `password`, `role` (USER\|ADMIN) |
| `GET` | `/users/{id}` | Get a single user by ID |
| `PATCH` | `/users/{id}` | Update `email`, `password`, `role`, and/or `active` |
| `DELETE` | `/users/{id}` | Delete a user |
