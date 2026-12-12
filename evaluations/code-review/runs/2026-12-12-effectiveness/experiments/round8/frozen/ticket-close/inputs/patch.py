def recipients(addresses):
    result = []
    for address in addresses[:3]:
        email = address.strip().lower()
        if email and email not in result:
            result.append(email)
    return result
