# Screenshot guide: Week 4 Day 1 Challenge 1 (Docker + PostgreSQL + Python)

**How:** press `Cmd + Shift + 4`, then `Spacebar`, and click the window (Terminal or Docker Desktop).
Save each file into [`screenshots/`](screenshots/) with the name below, then push:

```bash
cd ~/Desktop/week-4-day-1-challenge-1 && git add screenshots && git commit -m "Add screenshots" && git push
```

`postgres-db` is running right now. If Docker Desktop was restarted, run `docker start postgres-db` first.

| # | File name | Run this in Terminal (or open this) | What must be visible |
|---|---|---|---|
| 1 | `01_docker_ps.png` | `docker ps` | `postgres-db`, image `my-custom-postgres`, status **Up** |
| 2 | `02_init_scripts_logs.png` | `docker exec postgres-db ls /docker-entrypoint-initdb.d/` | `01-create-tables.sql` and `02-insert-data.sql` inside the container |
| 3 | `03_users_table.png` | `docker exec postgres-db psql -U postgres -d testdb -c "SELECT * FROM users ORDER BY id;"` | 7 users, including **Frank Miller** (volume) and **Grace Hopper** (added by Python) |
| 4 | `04_python_client.png` | `docker run --rm --network db-network python-db-client` | "Current users:" list printed by the Python container |
| 5 | `05_volume_and_network.png` | `docker volume ls && docker network ls` | `postgres-data` volume and `db-network` network |
| 6 | `06_images.png` | `docker images` | `my-custom-postgres` and `python-db-client` |
| 7 | `07_docker_desktop.png` | Docker Desktop → **Containers** | `postgres-db` running (green) |
| 8 | `08_persistence_test.png` | `docker rm -f postgres-db && docker run --name postgres-db --network db-network -v postgres-data:/var/lib/postgresql/data -d my-custom-postgres && sleep 5 && docker exec postgres-db psql -U postgres -d testdb -c "SELECT name FROM users WHERE name='Frank Miller';"` | Frank Miller is still there after the container was deleted and recreated |

When you're done: `docker stop postgres-db`. The data stays in the volume.
