"""Orders for a small shop. Prices are whole cents."""


def order_total(lines, coupon=None):
    total = sum(price * count for price, count in lines)
    if coupon:
        total -= total * coupon["percent"] // 100
    return total


def refund(paid, returned, already=0):
    return min(returned, paid)
