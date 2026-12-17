# ---------- IMPORTS: borrowing ready-made tools ----------
import sqlite3                 # Python's built-in tool for SQLite databases
import streamlit as st         # Streamlit, used here only for caching
from pathlib import Path       # Helps us work with file locations

# ---------- WHERE THE DATABASE FILE LIVES ----------
# __file__ is this file's own location: services/persistence/exercise_repository.py
# .parent = persistence folder, .parent.parent = services, .parent.parent.parent = GYMRAT
# So data.db will be created in the main GYMRAT folder.
_DB_PATH = str(Path(__file__).parent.parent.parent / "data.db")


# ---------- CONNECTING TO THE DATABASE ----------
# Streamlit re-runs the whole file on every click.
# cache_resource says: "create this once and reuse it" instead of reconnecting each time.
@st.cache_resource
def _get_connection():
    # connect() opens data.db (and creates the file if it doesn't exist yet)
    # check_same_thread=False: Streamlit uses several threads, so we allow sharing
    conn = sqlite3.connect(_DB_PATH, check_same_thread=False)

    # row_factory lets us read columns by name, like user["id"], instead of numbers
    conn.row_factory = sqlite3.Row
    return conn


# ---------- CREATING THE TABLES ----------
def init_db():
    conn = _get_connection()

    # "with conn:" saves (commits) the changes if everything works,
    # and undoes them if something goes wrong
    with conn:
        # Table 1: users (one row per person)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,  -- unique number, counts up by itself
                username   TEXT UNIQUE NOT NULL,               -- name; no duplicates, can't be empty
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- filled in automatically
            )
            """
        )

        # Table 2: exercises (one row per saved workout record)
        # We won't fill this until a later step, but we create it now.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS exercises (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id       INTEGER NOT NULL REFERENCES users(id),  -- which user this belongs to
                exercise_name TEXT    NOT NULL,                       -- e.g. "Squats"
                reps          INTEGER NOT NULL DEFAULT 0,             -- number of reps
                sets          INTEGER NOT NULL DEFAULT 0,             -- number of sets
                time          REAL    NOT NULL DEFAULT 0,             -- seconds (decimals allowed)
                created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    # "IF NOT EXISTS" means: skip creating if the table is already there,
    # so running this on every page load is safe.


# ---------- FINDING A USER ----------
def get_user(username):
    conn = _get_connection()

    # SELECT * = "get all columns". WHERE = "only rows matching this".
    # The ? is a safe placeholder; the real value goes in the brackets after it.
    # fetchone() returns the first matching row, or None if nobody matches.
    return conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()


# ---------- ADDING A NEW USER ----------
def create_user(username):
    conn = _get_connection()

    with conn:
        # INSERT INTO = "add a new row"
        conn.execute("INSERT INTO users (username) VALUES (?)", (username,))

    # Read the new row back so we can return its id and name
    return get_user(username)


# ---------- THE ONE WE ACTUALLY USE AT LOGIN ----------
def get_or_create_user(username):
    user = get_user(username)        # 1. look for this name

    if user is None:                 # 2. nobody found?
        user = create_user(username) #    then add them

    return user                      # 3. hand back the user either way

# ---------- SAVING A FINISHED SET ----------
# Every finished set (or group of sets) becomes ONE new row in the "exercises" table.
def add_exercise(user_id, exercise_name, reps, sets, seconds):
    conn = _get_connection()

    with conn:
        conn.execute(
            """
            INSERT INTO exercises (user_id, exercise_name, reps, sets, time)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, exercise_name, reps, sets, seconds),
        )


# ---------- READING THE HISTORY ----------
# One row per exercise per day, with the totals added up.
def get_history(user_id):
    conn = _get_connection()

    # GROUP BY = "combine rows that share the same exercise and day"
    # SUM(...)  = add up the numbers in each group
    # 'localtime' converts the saved time (stored in UTC) to your own clock,
    # so a workout at 11 pm doesn't land on the wrong date
    return conn.execute(
        """
        SELECT exercise_name,
               DATE(created_at, 'localtime') AS day,
               SUM(reps) AS reps,
               SUM(sets) AS sets,
               SUM(time) AS seconds
        FROM exercises
        WHERE user_id = ?
        GROUP BY exercise_name, day
        ORDER BY day DESC, exercise_name
        """,
        (user_id,),
    ).fetchall()