# Start with the official PostgreSQL image
FROM postgres:15

# Set our database configuration
ENV POSTGRES_DB=testdb
ENV POSTGRES_USER=postgres
ENV POSTGRES_PASSWORD=mypassword

# Files in /docker-entrypoint-initdb.d/ run automatically on first startup
COPY init-scripts/ /docker-entrypoint-initdb.d/
