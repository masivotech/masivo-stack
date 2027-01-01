"""Orders for a small shop. Prices are whole cents."""


def order_total(lines, coupon=None):
    total = sum(price * count for price, count in lines)
    if coupon and total > coupon["minimum"]:
        total -= total * coupon["percent"] // 100
    return total


def refund(paid, returned, already=0):
    """Refund part of an order. Never more than what is left."""
    left = paid - already
    return min(returned, left)


def refund_report(refunds):
    report = ""
    for name, cents in refunds:
        report += name + ": " + str(round(cents / 100, 2)) + "\n"
    return report
