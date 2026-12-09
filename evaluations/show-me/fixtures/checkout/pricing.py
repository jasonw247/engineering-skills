def total_cents(cart):
    return sum(item.cents * item.quantity for item in cart)
