const EventEmitter = require('events');

/**
 * RSV82 Radar CAN Bus Simulator
 */
class RadarCANSimulator extends EventEmitter {
  constructor(sensorId = 1, baseId = 0x310) {
    super();
    this.sensorId = sensorId;
    this.baseId = baseId;
    this.isRunning = false;
    this.updateInterval = null;
  }

  start() {
    console.log(`\n🚗 Radar Sensor ${this.sensorId} started`);
    console.log(`📍 Base CAN ID: 0x${this.baseId.toString(16).toUpperCase()}`);
    console.log(`⏱️  Update rate: 50Hz (20ms)\n`);
    
    this.isRunning = true;
    this.updateInterval = setInterval(() => {
      this.simulateRadarScan();
    }, 20);  // 50Hz update
  }

  simulateRadarScan() {
    const numObjects = Math.floor(Math.random() * 4);

    if (numObjects === 0) {
      this.sendKeepAlive();
    } else {
      for (let i = 0; i < numObjects; i++) {
        const object = this.generateRandomObject(i);
        this.sendObjectDetection(object);
      }
    }
  }

  generateRandomObject(objectIndex) {
    return {
      objectId: objectIndex,
      distance: (Math.random() * 30).toFixed(2),      // 0-30 meters
      velocity: (Math.random() * 20 - 10).toFixed(2), // -10 to +10 m/s
      angle: (Math.random() * 180 - 90).toFixed(2),   // -90 to +90 degrees
      rcs: (Math.random() * 10).toFixed(2)            // 0-10 dB
    };
  }

  sendObjectDetection(object) {
    const canId = this.baseId + object.objectId;

    const distanceCm = Math.round(object.distance * 100);
    const velocityCms = Math.round(object.velocity * 100);
    const angleDeg10 = Math.round(object.angle * 10);
    const rcsDb10 = Math.round(object.rcs * 10);

    const data = Buffer.alloc(8);
    data.writeUInt16LE(distanceCm, 0);
    data.writeInt16LE(velocityCms, 2);
    data.writeInt16LE(angleDeg10, 4);
    data.writeUInt16LE(rcsDb10, 6);

    const message = {
      id: canId,
      data: data,
      timestamp: Date.now()
    };

    console.log(`🎯 Object ${object.objectId}: ${object.distance}m, ${object.velocity}m/s, ${object.angle}°`);
    this.emit('canMessage', message);
  }

  sendKeepAlive() {
    const message = {
      id: this.baseId,
      data: Buffer.alloc(8, 0xFF),
      timestamp: Date.now()
    };
    this.emit('canMessage', message);
  }

  stop() {
    if (this.updateInterval) {
      clearInterval(this.updateInterval);
    }
    this.isRunning = false;
    console.log(`\n🛑 Radar Sensor ${this.sensorId} stopped\n`);
    process.exit(0);
  }
}

// Standalone run for testing
if (require.main === module) {
  const radar = new RadarCANSimulator(1, 0x310);

  radar.on('canMessage', (msg) => {
    const hexData = msg.data.toString('hex').toUpperCase();
    console.log(`   📤 CAN [0x${msg.id.toString(16).toUpperCase()}]: ${hexData}`);
  });

  radar.start();

  setTimeout(() => {
    radar.stop();
  }, 10000);
}

module.exports = RadarCANSimulator;
