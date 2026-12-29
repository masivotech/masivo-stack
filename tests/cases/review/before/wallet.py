import sqlite3


class WalletError(Exception):
    pass


def connect(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS wallets (
            id INTEGER PRIMARY KEY, owner TEXT NOT NULL, cents INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY, wallet_id INTEGER NOT NULL, cents INTEGER NOT NULL
        );
        """
    )
    return conn


def create(conn, owner):
    with conn:
        return conn.execute("INSERT INTO wallets (owner) VALUES (?)", (owner,)).lastrowid


def balance(conn, user, wallet_id):
    row = conn.execute(
        "SELECT cents FROM wallets WHERE id = ? AND owner = ?", (wallet_id, user)
    ).fetchone()
    if row is None:
        raise WalletError("wallet not found")
    return row[0]


def deposit(conn, user, wallet_id, cents):
    if cents < 0:
        raise WalletError("amount must be positive")
    balance(conn, user, wallet_id)
    with conn:
        conn.execute("UPDATE wallets SET cents = cents + ? WHERE id = ?", (cents, wallet_id))
        conn.execute("INSERT INTO entries (wallet_id, cents) VALUES (?, ?)", (wallet_id, cents))
