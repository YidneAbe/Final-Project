from dataclasses import dataclass

@dataclass
class Vehicle:
    id: int
    x: float
    y: float
    speed: float
    direction: float  # in degrees
    lane: int
    type: str  # "car", "truck", "motorcycle"
    length: float = 4.5
    width: float = 1.8
    
    def update_position(self, dt):
        # Convert direction to radians
        import math
        rad = math.radians(self.direction)
        self.x += self.speed * math.cos(rad) * dt
        self.y += self.speed * math.sin(rad) * dt