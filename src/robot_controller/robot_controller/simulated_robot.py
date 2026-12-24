import math


class SimulatedRobot:

    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.battery = 100.0

        self.speed = 0.5
        self.battery_per_meter = 0.5

    def distance_to(self, target_x, target_y):
        return math.hypot(
            target_x - self.x,
            target_y - self.y
        )

    def move_towards(self, target_x, target_y, dt=0.1):

        distance = self.distance_to(target_x, target_y)

        if distance < 0.001 or self.battery <= 0:
            return True

        step = min(self.speed * dt, distance)

        ratio = step / distance

        self.x += (target_x - self.x) * ratio
        self.y += (target_y - self.y) * ratio

        self.battery = max(
            0.0,
            self.battery - step * self.battery_per_meter
        )

        return self.distance_to(target_x, target_y) < 0.001

    def get_state(self):
        return {
            'x': round(self.x, 2),
            'y': round(self.y, 2),
            'battery': round(self.battery, 2)
        }
