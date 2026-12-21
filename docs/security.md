# Security

This educational application validates request length, uses parameterized SQL through SQLAlchemy, escapes user text in the browser, runs its container as a non-root user, and avoids storing application secrets in the repository.

Before public deployment, add:

- identity-provider authentication;
- role and organization authorization on every ticket operation;
- CSRF protection when cookie authentication is introduced;
- rate limits and request-size limits at the edge;
- managed secret storage and credential rotation;
- database migrations and least-privilege database roles;
- dependency, container, and static security scanning;
- retention, deletion, audit, and incident-response policies;
- redaction of sensitive values before persistence or logging.

Model outputs are suggestions. High-impact actions and customer-facing responses require human review.
