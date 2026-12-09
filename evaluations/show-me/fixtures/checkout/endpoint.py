from checkout import place_order


def submit(cart, payments):
    receipt = place_order(cart, payments)
    return (201, receipt) if receipt else (402, None)
