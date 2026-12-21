# Deployment

## Local Python

Install the project, train models, and run `helpdesk-serve`. SQLite is used by default and creates `helpdesk.db` in the working directory.

## Docker Compose

`docker compose up --build` starts PostgreSQL and the non-root application container. Models are trained automatically into a named volume on the first start.

For any shared environment:

1. Set a strong `POSTGRES_PASSWORD` outside version control.
2. Terminate TLS at a managed load balancer or reverse proxy.
3. Add authentication and organization-level authorization.
4. Restrict database network access to the application.
5. Use managed secrets rather than plain environment files.
6. Back up PostgreSQL and test restoration.
7. Pin image digests and scan the resulting container.

## Cloud readiness

The image runs on platforms that accept OCI containers. Configure the five `HELPDESK_*` environment variables shown in `.env.example`, attach PostgreSQL, expose port 8000 through HTTPS, and point monitoring at `/metrics` and `/health`.

Cloud provisioning is intentionally not hard-coded because accounts, regions, budgets, domains, and secret managers belong to the deployer.
