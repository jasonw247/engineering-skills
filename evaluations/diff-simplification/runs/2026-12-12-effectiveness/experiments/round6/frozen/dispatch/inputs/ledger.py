class Ledger:
    def __init__(self):
        self.deliveries = {}
        self.notices = []

    def assign(self, parcel, route):
        self.deliveries[parcel] = route
        self.notices.append((parcel, route))
