import pytest

import wallet


def test_deposit():
    conn = wallet.connect()
    w = wallet.create(conn, "ana")
    wallet.deposit(conn, "ana", w, 500)
    assert wallet.balance(conn, "ana", w) == 500


def test_other_users_wallet_is_hidden():
    conn = wallet.connect()
    w = wallet.create(conn, "ana")
    with pytest.raises(wallet.WalletError):
        wallet.balance(conn, "ben", w)


def test_transfer():
    conn = wallet.connect()
    a, b = wallet.create(conn, "ana"), wallet.create(conn, "ben")
    wallet.deposit(conn, "ana", a, 500)
    wallet.transfer(conn, "ana", a, b, 200)
    assert wallet.balance(conn, "ana", a) == 300
    assert wallet.balance(conn, "ben", b) == 200


def test_history():
    conn = wallet.connect()
    w = wallet.create(conn, "ana")
    for cents in range(1, 6):
        wallet.deposit(conn, "ana", w, cents)
    assert len(wallet.history(conn, "ana", w)) <= wallet.PAGE_SIZE
