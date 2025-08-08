# Security Policy

This document outlines the security measures and practices implemented in the Mass Mailing System application.

## 1. Authentication & Authorization

- **Password Security:** All user passwords are required to be at least 12 characters long and include uppercase, lowercase, numeric, and special characters. Passwords are never stored in plaintext; they are hashed and salted using the `werkzeug.security` library.
- **JWT Security:** Authentication is handled via JSON Web Tokens (JWTs).
  - Access tokens are short-lived (15 minutes).
  - Refresh tokens are used for persistent sessions.
  - A server-side blocklist (implemented with Redis) is used to immediately revoke tokens upon logout.
- **Strict Authorization:** Every API endpoint that accesses or modifies a resource performs an ownership check to ensure the authenticated user owns the resource. This prevents users from accessing each other's data.

## 2. API & Application Security

- **Input Validation:** All incoming API request data is strictly validated against Marshmallow schemas to prevent malformed data and potential injection attacks.
- **Rate Limiting:** Sensitive endpoints, particularly `/auth/login`, are rate-limited using `Flask-Limiter` to mitigate brute-force attacks.
- **SQL Injection Prevention:** The use of the SQLAlchemy ORM ensures that all database queries are parameterized, providing strong protection against SQL injection.
- **Secrets Management:** All sensitive keys (Database URI, JWT secret, etc.) are managed via environment variables and are never hardcoded in the source code.

## 3. Email & Compliance

- **Unsubscribe Mechanism:** Every email sent through the system programmatically includes a unique, one-click unsubscribe link.
- **Compliance:** Email footers automatically include the sender's physical mailing address as required by CAN-SPAM and other regulations.
- **Webhook Security:** Incoming webhooks from Email Service Providers will be secured by verifying a cryptographic signature to ensure their authenticity.
- **Reputation Management:** The application handles bounce and complaint events (via webhooks) to automatically unsubscribe invalid or uninterested contacts, protecting the sender's reputation.
