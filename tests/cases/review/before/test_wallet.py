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
