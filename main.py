import math
import random
import time
import threading
import sys
import winsound  # For Windows beep sounds
from dataclasses import dataclass
from typing import List
import pygame

# Initialize pygame for visualization
pygame.init()
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Real-Time Car Accident Prevention System")
clock = pygame.time.Clock()
font = pygame.font.SysFont('Arial', 16)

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
        rad = math.radians(self.direction)
        self.x += self.speed * math.cos(rad) * dt
        self.y += self.speed * math.sin(rad) * dt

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
        if not self.alert_sound_playing:
            self.alert_sound_playing = True
            
            try:
                if level == "high":
                    # High priority - urgent beep
                    winsound.Beep(1000, 800)  # Frequency: 1000Hz, Duration: 800ms
                    print("🔊 HIGH ALERT: Urgent collision warning!")
                elif level == "medium":
                    # Medium priority
                    winsound.Beep(800, 500)   # Frequency: 800Hz, Duration: 500ms
                    print("🔊 MEDIUM ALERT: Potential collision risk!")
                else:
                    # Low priority
                    winsound.Beep(600, 300)   # Frequency: 600Hz, Duration: 300ms
                    print("🔊 LOW ALERT: Vehicle approaching!")
            except Exception as e:
                print(f"Sound error: {e}")
                # Fallback if winsound doesn't work
                print('\a')  # System bell
            
            # Reset after sound completes
            threading.Timer(2.0, self.reset_alert_sound).start()
    
    def reset_alert_sound(self):
        self.alert_sound_playing = False

def draw_vehicle(screen, vehicle, color):
    # Draw vehicle as a rectangle
    rect_width = int(vehicle.width * 5)  # Scale for visualization
    rect_height = int(vehicle.length * 5)
    
    # Calculate corners based on direction
    angle_rad = math.radians(vehicle.direction)
    cos_val = math.cos(angle_rad)
    sin_val = math.sin(angle_rad)
    
    # Vehicle corners
    corners = [
        (-rect_width/2, -rect_height/2),
        (rect_width/2, -rect_height/2),
        (rect_width/2, rect_height/2),
        (-rect_width/2, rect_height/2)
    ]
    
    # Rotate and translate corners
    rotated_corners = []
    for x, y in corners:
        rx = x * cos_val - y * sin_val
        ry = x * sin_val + y * cos_val
        rotated_corners.append((vehicle.x + rx, vehicle.y + ry))
    
    # Draw vehicle
    pygame.draw.polygon(screen, color, rotated_corners)
    pygame.draw.polygon(screen, (0, 0, 0), rotated_corners, 2)
    
    # Draw vehicle ID
    text = font.render(str(vehicle.id), True, (0, 0, 0))
    screen.blit(text, (vehicle.x - text.get_width()//2, vehicle.y - text.get_height()//2))

def draw_detection_radius(screen, vehicle, radius):
    pygame.draw.circle(screen, (100, 100, 255, 100), (int(vehicle.x), int(vehicle.y)), radius, 1)

def main():
    system = AccidentPreventionSystem()
    
    # Create some initial vehicles
    system.add_vehicle(Vehicle(1, 200, 300, 15, 0, 1, "car"))  # Moving right
    system.add_vehicle(Vehicle(2, 500, 300, 10, 0, 1, "car"))  # Moving right, slower
    system.add_vehicle(Vehicle(3, 400, 200, 12, 90, 2, "truck"))  # Moving down
    system.add_vehicle(Vehicle(4, 600, 400, 8, 270, 3, "motorcycle"))  # Moving up
    
    running = True
    last_update_time = time.time()
    
    while running:
        current_time = time.time()
        dt = current_time - last_update_time
        last_update_time = current_time
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # Add a random vehicle when space is pressed
                    new_id = len(system.vehicles) + 1
                    x = random.randint(100, WIDTH-100)
                    y = random.randint(100, HEIGHT-100)
                    speed = random.uniform(5, 20)
                    direction = random.choice([0, 90, 180, 270])
                    lane = random.randint(1, 3)
                    vehicle_type = random.choice(["car", "truck", "motorcycle"])
                    system.add_vehicle(Vehicle(new_id, x, y, speed, direction, lane, vehicle_type))
        
        # Update vehicle positions
        for vehicle in system.vehicles:
            vehicle.update_position(dt)
            
            # Wrap around screen edges
            if vehicle.x < 0:
                vehicle.x = WIDTH
            elif vehicle.x > WIDTH:
                vehicle.x = 0
            if vehicle.y < 0:
                vehicle.y = HEIGHT
            elif vehicle.y > HEIGHT:
                vehicle.y = 0
        
        # Detect potential collisions
        system.detect_potential_collisions()
        
        # Play alert sounds for high priority alerts
        for alert in system.alerts:
            if alert.level == "high":
                system.play_alert_sound(alert.level)
                break
        
        # Draw everything
        screen.fill((240, 240, 240))
        
        # Draw lanes
        for i in range(1, 4):
            lane_y = 100 + i * 100
            pygame.draw.line(screen, (150, 150, 150), (0, lane_y), (WIDTH, lane_y), 2)
        
        # Draw vehicles and their detection radii
        for vehicle in system.vehicles:
            color = (0, 0, 255)  # Default blue
            if any(alert.vehicle_id == vehicle.id for alert in system.alerts):
                color = (255, 0, 0)  # Red for vehicles with alerts
            
            draw_detection_radius(screen, vehicle, system.detection_radius)
            draw_vehicle(screen, vehicle, color)
        
        # Draw alerts panel
        pygame.draw.rect(screen, (220, 220, 220), (10, 10, 400, 150))
        alert_title = font.render("Collision Prevention System - Active Alerts", True, (0, 0, 0))
        screen.blit(alert_title, (20, 20))
        
        if system.alerts:
            for i, alert in enumerate(system.alerts):
                alert_color = (255, 0, 0) if alert.level == "high" else (255, 165, 0) if alert.level == "medium" else (255, 255, 0)
                alert_text = font.render(f"{alert.level.upper()}: {alert.message} (TTC: {alert.time_to_collision:.1f}s)", True, alert_color)
                screen.blit(alert_text, (20, 50 + i * 25))
                
                action = system.get_recommended_action(alert)
                action_text = font.render(f"Recommended: {action}", True, (0, 100, 0))
                screen.blit(action_text, (20, 50 + i * 25 + 12))
        else:
            no_alerts = font.render("No collision risks detected", True, (0, 150, 0))
            screen.blit(no_alerts, (20, 50))
        
        # Draw stats
        stats_text = font.render(f"Vehicles tracked: {len(system.vehicles)} | Detection radius: {system.detection_radius}m", True, (0, 0, 0))
        screen.blit(stats_text, (20, HEIGHT - 30))
        help_text = font.render("Press SPACE to add random vehicles", True, (0, 0, 0))
        screen.blit(help_text, (20, HEIGHT - 50))
        
        pygame.display.flip()
        clock.tick(30)  # 30 FPS
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()