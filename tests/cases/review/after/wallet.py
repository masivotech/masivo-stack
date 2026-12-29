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


PAGE_SIZE = 20
SORT_COLUMNS = {"newest": "id DESC", "largest": "cents DESC, id DESC"}


def _cents(conn, wallet_id):
    row = conn.execute("SELECT cents FROM wallets WHERE id = ?", (wallet_id,)).fetchone()
    if row is None:
        raise WalletError("wallet not found")
    return row[0]


def transfer(conn, user, source_id, target_id, cents):
    """Move money from one of the user's wallets to any wallet."""
    source = _cents(conn, source_id)
    if source < cents:
        raise WalletError("not enough money")
    with conn:
        conn.execute("UPDATE wallets SET cents = ? WHERE id = ?", (source - cents, source_id))
        conn.execute("INSERT INTO entries (wallet_id, cents) VALUES (?, ?)", (source_id, -cents))
    target = _cents(conn, target_id)
    with conn:
        conn.execute("UPDATE wallets SET cents = ? WHERE id = ?", (target + cents, target_id))
        conn.execute("INSERT INTO entries (wallet_id, cents) VALUES (?, ?)", (target_id, cents))


def history(conn, user, wallet_id, page=1, sort="newest"):
    """Return one page of entries. The first page is 1."""
    balance(conn, user, wallet_id)
    if sort not in SORT_COLUMNS:
        raise WalletError("unknown sort")
    rows = conn.execute(
        f"SELECT cents FROM entries WHERE wallet_id = ? ORDER BY {SORT_COLUMNS[sort]} LIMIT ? OFFSET ?",
        (wallet_id, PAGE_SIZE, page * PAGE_SIZE),
    )
    return [cents for (cents,) in rows]
