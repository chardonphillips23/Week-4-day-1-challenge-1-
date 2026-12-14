# Week 4 Day 1 Challenge 1: Containerizing PostgreSQL and Python

Run PostgreSQL in Docker, seed it automatically with init scripts, keep its data in a volume, and connect a Python container to it over a Docker network. The brief is in [`challenge-1-containerizing-postgresql-and-python.md`](challenge-1-containerizing-postgresql-and-python.md).

## Files
| File | Purpose |
|---|---|
| `init-scripts/01-create-tables.sql` | Creates the `users` table |
| `init-scripts/02-insert-data.sql` | Adds 5 sample users |
| `Dockerfile` | Custom Postgres image that runs the init scripts on first start |
| `db_manager.py` | Python script that lists and adds users |
| `Dockerfile.python` | Image for the Python client |
| `evidence/` | Terminal output from each step |
| `screenshots/` | Screenshots (see [`SCREENSHOTS.md`](SCREENSHOTS.md)) |

## Proof it works
| Step | What it shows | Evidence |
|---|---|---|
| 1 | Postgres running; data lost when the container was deleted (no volume) | `step1-docker-ps.txt`, `step1-data-gone.txt` |
| 3 | Custom image built; init scripts ran automatically (5 users) | `step3-build.txt`, `step3-init-logs.txt`, `step3-users.txt` |
| 4 | Frank Miller survived the container being deleted, thanks to the `postgres-data` volume | `step4-persistence.txt` |
| 5 | Python client image built | `step5-build.txt` |
| 6 | Python container reached `postgres-db` over `db-network`, listed users and added Grace Hopper | `step6-list.txt`, `step6-add-grace.txt`, `step6-list-again.txt` |
| 7 | `docker exec`: count query, running containers, interactive psql (ORDER BY and UPDATE), bash inside the container | `step7-count.txt`, `step7-running-containers.txt`, `step7-psql.txt`, `step7-bash.txt` |
| 8 | Final images, volumes and networks | `step8-review.txt` |
| Re-check (Dec 14) | Restarted `postgres-db`: all 7 users still in the `postgres-data` volume, and the Python client still reads them over `db-network` | `reverify-2026-12-14.txt` |

## How to reproduce
Run these from this folder:

    docker build -t my-custom-postgres .
    docker build -f Dockerfile.python -t python-db-client .
    docker network create db-network
    docker volume create postgres-data
    docker run --name postgres-db --network db-network -v postgres-data:/var/lib/postgresql/data -d my-custom-postgres
    docker run --rm --network db-network python-db-client
    docker run --rm --network db-network python-db-client python db_manager.py "Grace Hopper" "grace@example.com" 85

## What I learned
- Containers lose their data when they are deleted, unless the data lives in a volume.
- Scripts in `/docker-entrypoint-initdb.d/` set up the database automatically, but only the first time a volume is used.
- Containers on the same Docker network can reach each other by container name (`postgres-db`), so no IP addresses are needed.
- `docker exec` runs commands inside a running container, which is useful for debugging.
- Docker warned me (`SecretsUsedInArgOrEnv`) that putting a password in a Dockerfile `ENV` is unsafe. In a real project I would pass secrets at runtime or use a secrets manager.

## Problems I hit
- I accidentally created `Dockerfile` and the `.sql` files as folders, so the build failed with `not a regular file`. I recreated them as files.
- Port 5432 was already taken when two Postgres containers ran at once, so I had to stop the first one.
- Docker Desktop stopped partway through, so I restarted it and ran `docker start postgres-db`.
