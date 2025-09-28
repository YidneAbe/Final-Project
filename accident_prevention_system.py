import math
import threading
from dataclasses import dataclass
from typing import List

from vehicle import Vehicle

@dataclass
class Alert:
    level: str  # "low", "medium", "high"
    message: str
    vehicle_id: int
    distance: float
    time_to_collision: float

class AccidentPreventionSystem:
    def __init__(self):
        self.vehicles = []
        self.alerts = []
        self.alert_sound_playing = False
        self.detection_radius = 500  # meters
        self.same_lane_threshold = 50  # meters for same lane alerts
        self.cross_lane_threshold = 30  # meters for crossing paths
        
    def add_vehicle(self, vehicle):
        self.vehicles.append(vehicle)
        
    def calculate_distance(self, v1, v2):
        return math.sqrt((v1.x - v2.x)**2 + (v1.y - v2.y)**2)
    
    def calculate_time_to_collision(self, v1, v2):
        # Simple calculation - in a real system, this would be more complex
        distance = self.calculate_distance(v1, v2)
        relative_speed = abs(v1.speed - v2.speed) if self.are_vehicles_same_direction(v1, v2) else v1.speed + v2.speed
        
        if relative_speed == 0:
            return float('inf')
        
        return distance / relative_speed
    
    def are_vehicles_same_direction(self, v1, v2):
        # Check if vehicles are moving in roughly the same direction
        angle_diff = abs(v1.direction - v2.direction) % 360
        return angle_diff < 45 or angle_diff > 315
    
    def detect_potential_collisions(self):
        self.alerts = []
        
        for i, v1 in enumerate(self.vehicles):
            for j, v2 in enumerate(self.vehicles[i+1:], i+1):
                distance = self.calculate_distance(v1, v2)
                
                if distance < self.detection_radius:
                    ttc = self.calculate_time_to_collision(v1, v2)
                    
                    # Check for different collision scenarios
                    if v1.lane == v2.lane and self.are_vehicles_same_direction(v1, v2):
                        # Same lane, same direction - rear-end collision risk
                        if ttc < 5:  # 5 seconds threshold
                            self.alerts.append(Alert(
                                level="high",
                                message=f"Rear-end collision risk with vehicle {v2.id}",
                                vehicle_id=v2.id,
                                distance=distance,
                                time_to_collision=ttc
                            ))
                        elif ttc < 10:
                            self.alerts.append(Alert(
                                level="medium",
                                message=f"Approaching vehicle {v2.id} in same lane",
                                vehicle_id=v2.id,
                                distance=distance,
                                time_to_collision=ttc
                            ))
                    
                    # Check for crossing paths (intersection-like scenarios)
                    elif not self.are_vehicles_same_direction(v1, v2) and distance < self.cross_lane_threshold:
                        if ttc < 3:
                            self.alerts.append(Alert(
                                level="high",
                                message=f"Crossing path collision risk with vehicle {v2.id}",
                                vehicle_id=v2.id,
                                distance=distance,
                                time_to_collision=ttc
                            ))
    
    def get_recommended_action(self, alert):
        if "rear-end" in alert.message.lower():
            return "Reduce speed and increase following distance"
        elif "crossing" in alert.message.lower():
            return "Stop and check surroundings before proceeding"
        else:
            return "Maintain awareness and be prepared to brake"
    
    def play_alert_sound(self, level):
        # In a real implementation, this would play different sounds based on alert level
        if not self.alert_sound_playing:
            self.alert_sound_playing = True
            # Simulate sound with a print statement
            print(f"ALERT SOUND: {level.upper()} priority alert!")
            # Reset after a short time
            threading.Timer(2.0, self.reset_alert_sound).start()
    
    def reset_alert_sound(self):
        self.alert_sound_playing = False