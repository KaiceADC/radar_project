# can_simulator.py
# Python equivalent of can-simulator.js
# Delphi/RSV82 Radar CAN Bus Simulator running at 50Hz

import threading
import random
import time
import struct
from typing import Callable, Dict, Any

class RadarCANSimulator:
    """Delphi/RSV82 Radar CAN Bus Simulator - generates realistic CAN messages at 50Hz"""
    
    def __init__(self, sensor_id: int = 1, base_id: int = 0x310):
        self.sensor_id = sensor_id
        self.base_id = base_id
        self.is_running = False
        self.update_interval = None
        self.callbacks = {}
        
    def on(self, event: str, callback: Callable):
        """Register a callback for an event"""
        if event not in self.callbacks:
            self.callbacks[event] = []
        self.callbacks[event].append(callback)
        
    def emit(self, event: str, data: Any):
        """Emit an event with data to all registered callbacks"""
        if event in self.callbacks:
            for callback in self.callbacks[event]:
                callback(data)
    
    def start(self):
        """Start the radar CAN bus simulator"""
        print(f"\n🚗 Radar Sensor {self.sensor_id} started")
        print(f"📍 Base CAN ID: 0x{self.base_id:X}")
        print(f"⏱️  Update rate: 50Hz (20ms)\n")
        self.is_running = True
        
        # Run simulation in background thread
        self.update_interval = threading.Thread(target=self._run_simulation, daemon=True)
        self.update_interval.start()
        
    def _run_simulation(self):
        """Background thread that simulates radar scans at 50Hz"""
        while self.is_running:
            self.simulate_radar_scan()
            time.sleep(0.02)  # 50Hz = 20ms
    
    def simulate_radar_scan(self):
        """Simulate a single radar scan with 0-3 random objects"""
        num_objects = random.randint(0, 3)
        
        if num_objects == 0:
            self.send_keep_alive()
        else:
            for i in range(num_objects):
                obj = self.generate_random_object(i)
                self.send_object_detection(obj)
    
    def generate_random_object(self, object_index: int) -> Dict[str, float]:
        """Generate a random detected object with realistic values"""
        return {
            'objectId': object_index,
            'distance': round(random.random() * 30, 2),
            'velocity': round(random.random() * 20 - 10, 2),
            'angle': round(random.random() * 180 - 90, 2),
            'rcs': round(random.random() * 10, 2)
        }
    
    def send_object_detection(self, obj: Dict[str, Any]):
        """Send a CAN message for detected object"""
        can_id = self.base_id + obj['objectId']
        
        # Convert values to raw CAN format
        distance_cm = int(obj['distance'] * 100)
        velocity_cms = int(obj['velocity'] * 100)
        angle_deg10 = int(obj['angle'] * 10)
        rcs_db10 = int(obj['rcs'] * 10)
        
        # Pack data into 8-byte CAN message (little-endian)
        data = struct.pack('<HhhhH', distance_cm, velocity_cms, angle_deg10, 0, rcs_db10)
        data = data[:8]  # Ensure exactly 8 bytes
        
        message = {
            'id': can_id,
            'data': data,
            'timestamp': time.time()
        }
        
        print(f"🎯 Object {obj['objectId']}: {obj['distance']}m, {obj['velocity']}m/s, {obj['angle']}°")
        self.emit('canMessage', message)
    
    def send_keep_alive(self):
        """Send a keep-alive CAN message"""
        data = bytes([0xFF] * 8)
        message = {
            'id': self.base_id,
            'data': data,
            'timestamp': time.time()
        }
        self.emit('canMessage', message)
    
    def stop(self):
        """Stop the radar simulator"""
        if self.update_interval:
            self.is_running = False
            self.update_interval.join(timeout=2.0)
        
        self.is_running = False
        print(f"\n🛑 Radar Sensor {self.sensor_id} stopped\n")

# Main execution
if __name__ == "__main__":
    radar = RadarCANSimulator(sensor_id=1, base_id=0x310)
    
    # Register CAN message callback
    def on_can_message(msg):
        hex_data = msg['data'].hex().upper()
        print(f" 📤 CAN [0x{msg['id']:X}]: {hex_data}")
    
    radar.on('canMessage', on_can_message)
    radar.start()
    
    # Run for 10 seconds
    time.sleep(10)
    radar.stop()
