# Challenege: Containerizing PostgreSQL and Python

## Student work directory

Complete this challenge in **this folder**
(`challenges/challenge01-project/`) in your fork. Keep this brief here; commit
and push your work alongside it for Day 1.

Ever tried to set up a database on a new machine and spent hours fighting with installation issues, version conflicts, and configuration headaches? Yeah, we've all been there. Today we're going to solve that problem with Docker.

By the end of this challenege, you'll have a PostgreSQL database and Python environment running in containers, talking to each other, and you'll understand why this approach makes DevOps engineers sleep better at night.

## Project Setup

Let's keep things organized:

```bash
mkdir docker-db-challenege
cd docker-db-challenege
```

But before we start actually creating containers, we'll need to create an account (I know...) with the [Docker people](https://hub.docker.com/). Once you create an account, you will be able to pull images and create your own--just like Github, but for images.

```bash
docker login
```

## Step 1: Get PostgreSQL Running in a Container

Let's start simple. We'll grab the official PostgreSQL image and get it running:

```bash
# Pull the PostgreSQL image
docker pull postgres:15

# Run it with some basic configuration
docker run --name my-postgres \
  -e POSTGRES_DB=testdb \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=mypassword \
  -p 5432:5432 \
  -d postgres:15

# Check if it's running
docker ps
```

That's it! You now have a PostgreSQL database running. Let's see if we can connect to it:

```bash
# Connect by running psql inside the container
docker exec -it my-postgres psql -U postgres -d testdb
```

This is just like what we did in the Python example. The difference is that we are now accessing the container while it's already running.

Let's create a simple users table to test things out:

```sql
-- Create a simple users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    age INTEGER
);

-- Insert some test data
INSERT INTO users (name, email, age) VALUES
('Alice Johnson', 'alice@example.com', 28),
('Bob Smith', 'bob@example.com', 34),
('Carol Davis', 'carol@example.com', 22);

-- Check our data
SELECT * FROM users;

-- Exit psql
\q
```

Cool, that worked. But what happens if we delete our container? Let's find out:

```bash
# Stop and remove the container
docker stop my-postgres
docker rm my-postgres

# Start a new container
docker run --name my-postgres-2 \
  -e POSTGRES_DB=testdb \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=mypassword \
  -p 5432:5432 \
  -d postgres:15

# Check if our data is still there
docker exec -it my-postgres-2 psql -U postgres -d testdb -c "SELECT * FROM users;"
```

Oops, it's gone! That's because the data was stored inside the container, not in a persistent volume. We'll fix that, but first let's learn the proper way to initialize a database.

## Step 2: Create Initialization Scripts

Professional databases don't get set up manually. We use scripts that run automatically. Let's create some:

```bash
# Create directory for our SQL initialization scripts
mkdir init-scripts

# Create the table creation script
cat > init-scripts/01-create-tables.sql << 'EOF'
-- Create users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    age INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
EOF

# Create the data insertion script
cat > init-scripts/02-insert-data.sql << 'EOF'
-- Insert sample users
INSERT INTO users (name, email, age) VALUES
('Alice Johnson', 'alice@example.com', 28),
('Bob Smith', 'bob@example.com', 34),
('Carol Davis', 'carol@example.com', 22),
('David Wilson', 'david@example.com', 31),
('Eve Brown', 'eve@example.com', 26);
EOF
```

Much cleaner, right? Now let's create a custom Docker image that includes these scripts.

## Step 3: Build a Custom PostgreSQL Image

Create a Dockerfile that automatically runs our initialization scripts:

```dockerfile
# Start with the official PostgreSQL image
FROM postgres:15

# Set our database configuration
ENV POSTGRES_DB=testdb
ENV POSTGRES_USER=postgres
ENV POSTGRES_PASSWORD=mypassword

# Copy our initialization scripts
# Files in /docker-entrypoint-initdb.d/ run automatically on first startup
COPY init-scripts/ /docker-entrypoint-initdb.d/

# The base PostgreSQL image handles the rest
```

Build your custom image:

```bash
# Build the custom image
docker build -t my-custom-postgres .

# Clean up the old container first
docker stop my-postgres-2
docker rm my-postgres-2

# Run your custom image
docker run --name postgres-with-data \
  -p 5432:5432 \
  -d my-custom-postgres

# Check the logs to see the initialization scripts running
docker logs postgres-with-data

# Connect and verify the data is there
docker exec -it postgres-with-data psql -U postgres -d testdb -c "SELECT * FROM users;"
```

Beautiful! Now our database initializes itself automatically.

## Step 4: Add Data Persistence

Let's make sure our data survives container restarts:

```bash
# Stop the current container
docker stop postgres-with-data
docker rm postgres-with-data

# Create a volume for data persistence
docker volume create postgres-data

# Run with the volume mounted
docker run --name postgres-persistent \
  -p 5432:5432 \
  -v postgres-data:/var/lib/postgresql/data \
  -d my-custom-postgres

# Connect and add some new data
docker exec -it postgres-persistent psql -U postgres -d testdb
```

```sql
INSERT INTO users (name, email, age) VALUES ('Frank Miller', 'frank@example.com', 45);
SELECT * FROM users;
\q
```

Now let's test persistence:

```bash
# Stop and remove the container
docker stop postgres-persistent
docker rm postgres-persistent

# Start a new container with the same volume
docker run --name postgres-persistent-2 \
  -p 5432:5432 \
  -v postgres-data:/var/lib/postgresql/data \
  -d my-custom-postgres

# Check if Frank is still there
docker exec -it postgres-persistent-2 psql -U postgres -d testdb -c "SELECT * FROM users WHERE name = 'Frank Miller';"
```

Success! The data persisted even though we destroyed the container.

## Step 5: Set Up a Python Container

Now let's create a Python container that can interact with our database. First, let's create a simple Python script:

```bash
# Create a Python script that connects to PostgreSQL
cat > db_manager.py << 'EOF'
import psycopg
import sys

def connect_to_db():
    try:
        conn = psycopg.connect(
            host="postgres-db",  # This will be our container name
            database="testdb",
            user="postgres",
            password="mypassword"
        )
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None

def add_user(name, email, age):
    conn = connect_to_db()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO users (name, email, age) VALUES (%s, %s, %s)",
                (name, email, age)
            )
            conn.commit()
            print(f"Added user: {name}")
        except Exception as e:
            print(f"Error adding user: {e}")
        finally:
            conn.close()

def list_users():
    conn = connect_to_db()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("SELECT id, name, email, age FROM users")
            users = cur.fetchall()
            print("\nCurrent users:")
            for user in users:
                print(f"ID: {user[0]}, Name: {user[1]}, Email: {user[2]}, Age: {user[3]}")
        except Exception as e:
            print(f"Error listing users: {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    if len(sys.argv) == 4:
        name, email, age = sys.argv[1], sys.argv[2], int(sys.argv[3])
        add_user(name, email, age)

    list_users()
EOF

# Create a Dockerfile for our Python app
cat > Dockerfile.python << 'EOF'
FROM python:3.11

# Install PostgreSQL client library
RUN pip install "psycopg[binary]"

# Set working directory
WORKDIR /app

# Copy our script
COPY db_manager.py .

# Default command
CMD ["python", "db_manager.py"]
EOF

# Build the Python image
docker build -f Dockerfile.python -t python-db-client .
```

## Step 6: Connect Containers with Docker Network

Right now our Python container can't talk to our PostgreSQL container because they're isolated. Let's fix that:

```bash
# Create a custom network
docker network create db-network

# Stop our current PostgreSQL container and restart it on the network
docker stop postgres-persistent-2
docker rm postgres-persistent-2

docker run --name postgres-db \
  --network db-network \
  -p 5432:5432 \
  -v postgres-data:/var/lib/postgresql/data \
  -d my-custom-postgres

# Now run our Python container on the same network to list users
docker run --name python-client \
  --network db-network \
  python-db-client

# Add a new user via Python
docker run --name python-add-user \
  --network db-network \
  python-db-client python db_manager.py "Grace Hopper" "grace@example.com" 85

# List users again to see our addition
docker run --name python-list-again \
  --network db-network \
  python-db-client

# Clean up the one-time containers
docker rm python-client python-add-user python-list-again
```

## Step 7: Practice Docker exec

One of the most useful skills is being able to run commands inside running containers from your local machine. Let's practice:

```bash
# Run SQL commands directly from your terminal
docker exec -it postgres-db psql -U postgres -d testdb -c "SELECT COUNT(*) FROM users;"

# Start an interactive SQL session
docker exec -it postgres-db psql -U postgres -d testdb

# Inside the SQL session, try some queries:
# SELECT * FROM users ORDER BY age DESC;
# UPDATE users SET age = 30 WHERE name = 'Alice Johnson';
# \q to exit

# You can also run bash inside the container
docker exec -it postgres-db bash

# Inside the container you can explore the filesystem
# ls /docker-entrypoint-initdb.d/
# cat /docker-entrypoint-initdb.d/01-create-tables.sql
# exit to get back to your host machine
```

## Step 8: Cleanup and Review

Let's clean up our containers and review what we've learned:

```bash
# Stop all running containers
docker stop postgres-db

# Remove containers (data stays in the volume)
docker rm postgres-db

# List what we have
docker images
docker volume ls
docker network ls

# If you want to completely start fresh, you can remove everything:
# docker volume rm postgres-data
# docker network rm db-network
# docker rmi my-custom-postgres python-db-client
```

## What We Accomplished

You've successfully:

- Containerized a PostgreSQL database with automatic initialization
- Created persistent data storage using Docker volumes
- Built a custom Python application that connects to the database
- Used Docker networks to enable container-to-container communication
- Learned to use `docker exec` to interact with running containers
- Populated the database using both SQL files and Python scripts

This setup mimics real-world DevOps scenarios where databases and applications run in separate containers, communicate over networks, and persist data independently of container lifecycles. The skills you've learned here directly apply to container orchestration platforms like Kubernetes, making this knowledge immediately valuable for production environments.

> [Day Overview](../../README.md)

## Deliverables

Your pull request should have:

- The artifacts this brief calls for (code, configuration, tests, and documentation) under `challenges/challenge01-project/` on your working branch.

Provide documentation with proof of the following: any AWS console work, running containers, deployed endpoints, or other infrastructure that cannot be represented as plain repository files alone—include evidence your instructor can review (screenshots, logs, or clear verification steps).
