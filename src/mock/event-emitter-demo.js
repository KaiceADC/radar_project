const EventEmitter = require('events');

class SimpleRadarSimulator extends EventEmitter {
  constructor() {
    super();
    this.isRunning = false;
  }

  start() {
    console.log('🚀 Radar simulator started');
    this.isRunning = true;
    
    let messageCount = 0;
    
    this.interval = setInterval(() => {
      const radarData = {
        distance: (Math.random() * 30).toFixed(2),
        velocity: (Math.random() * 20 - 10).toFixed(2),
        angle: (Math.random() * 180 - 90).toFixed(1)
      };
      
      messageCount++;
      this.emit('detection', radarData);
    }, 1000);
  }

  stop() {
    clearInterval(this.interval);
    this.isRunning = false;
    console.log('🛑 Radar simulator stopped');
  }
}

const radar = new SimpleRadarSimulator();

radar.on('detection', (data) => {
  console.log('📡 Object detected:', data);
});

radar.start();

setTimeout(() => {
  radar.stop();
  process.exit(0);
}, 6000);
