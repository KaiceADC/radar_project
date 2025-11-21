# event_emitter_demo.py
# Python equivalent of event-emitter-demo.js
# Simple Radar Simulator using threading and callbacks

import threading
import random
import time
from typing import Callable, Dict, Any

class SimpleRadarSimulator:
    """Basic radar simulator using Python threading instead of EventEmitter"""
    
    def __init__(self):
        self.is_running = False
        self.interval_thread = None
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
        """Start the radar simulator"""
        print("🚀 Radar simulator started")
        self.is_running = True
        self.message_count = 0
        
        # Run simulation in background thread
        self.interval_thread = threading.Thread(target=self._run_simulation, daemon=True)
        self.interval_thread.start()
        
    def _run_simulation(self):
        """Background thread that generates radar data at 1Hz"""
        while self.is_running:
            radar_data = {
                'distance': round(random.random() * 30, 2),
                'velocity': round(random.random() * 20 - 10, 2),
                'angle': round(random.random() * 180 - 90, 1)
            }
            self.message_count += 1
            self.emit('detection', radar_data)
            time.sleep(1.0)
    
    def stop(self):
        """Stop the radar simulator"""
        self.is_running = False
        if self.interval_thread:
            self.interval_thread.join(timeout=2.0)
        print("🛑 Radar simulator stopped")

# Main execution
if __name__ == "__main__":
    radar = SimpleRadarSimulator()
    
    # Register detection callback
    def on_detection(data):
        print(f"📡 Object detected: {data}")
    
    radar.on('detection', on_detection)
    radar.start()
    
    # Run for 6 seconds
    time.sleep(6)
    radar.stop()
