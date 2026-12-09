from pricing import total_cents


def place_order(cart, payments):
    cents = total_cents(cart)
    return payments.charge(cents)
