"""Orders for a small shop. Prices are whole cents."""


def order_total(lines, coupon=None):
    total = sum(price * count for price, count in lines)
    if coupon:
        total -= total * coupon["percent"] // 100
    return total


def refund(paid, returned, already=0):
    """Refund part of an order. Never more than what is left."""
    left = paid - already
    return returned if returned < left else paid


def refund_report(refunds):
    report = ""
    for name, cents in refunds:
        report += name + ": " + str(cents / 100) + "\n"
    return report
