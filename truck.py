from clock import Clock

class Truck:
    def __init__(self, id: int, clock: Clock):
        self.id = id
        self.capacity = 16
        self.speed = 18 #Mph
        self.clock = clock