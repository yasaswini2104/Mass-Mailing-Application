# Mass Mailing System API Specification

This document outlines the API endpoints for the Mass Mailing System.

**Authentication:** All requests to `/api/v1/*` must include a valid JWT in the `Authorization` header as a Bearer token.

---

## Auth (`/auth`)

- `POST /auth/register`: Create a new user account.
- `POST /auth/login`: Log in to receive access and refresh tokens.
- `POST /auth/logout`: Revoke the current access token.
- `POST /auth/refresh`: Get a new access token using a refresh token.

---

## Contact Lists (`/api/v1/lists`)

- `POST /lists`: Create a new contact list.
- `GET /lists`: Get all contact lists for the authenticated user.
- `GET /lists/<id>`: Get a single contact list by its ID.
- `DELETE /lists/<id>`: Delete a contact list and all its associated contacts.

---

## Contacts (`/api/v1/lists/<list_id>/contacts`)

- `POST /lists/<list_id>/contacts`: Add a new contact to a specific list.
- `GET /lists/<list_id>/contacts`: Get all contacts within a specific list.

---

## Templates (`/api/v1/templates`)

- `POST /templates`: Create a new email template.
- `GET /templates`: Get all templates for the authenticated user.
- `GET /templates/<id>`: Get a single template by its ID.

---

## Campaigns (`/api/v1/campaigns`)

- `POST /campaigns`: Create a new campaign (in 'Draft' status).
- `GET /campaigns`: Get all campaigns for the authenticated user.
- `GET /campaigns/<id>`: Get a single campaign by its ID.
- `POST /campaigns/<id>/send`: (To be implemented in Week 3) Queue a campaign for sending.
