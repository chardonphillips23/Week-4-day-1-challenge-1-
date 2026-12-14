import psycopg
import sys

def connect_to_db():
    try:
        conn = psycopg.connect(
            host="postgres-db",  # This will be our container name
            dbname="testdb",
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
