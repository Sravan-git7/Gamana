/**
 * Generate dynamic stats based on current hour
 */
const getDynamicStats = () => {
  const hour = new Date().getHours();
  let baseLevel = 40;
  
  // Peak hours logic
  if ((hour >= 8 && hour <= 10) || (hour >= 17 && hour <= 19)) {
    baseLevel = 85;
  } else if (hour >= 23 || hour <= 5) {
    baseLevel = 15;
  }

  return {
    totalVehicles: Math.floor(10000 + Math.random() * 5000),
    avgSpeed: 60 - (baseLevel / 2),
    congestionLevel: baseLevel + Math.floor(Math.random() * 10),
    activeSignals: 120 + Math.floor(Math.random() * 15),
    trends: {
      totalVehicles: +(Math.random() * 8).toFixed(1),
      avgSpeed: -(Math.random() * 4).toFixed(1),
      congestionLevel: +(Math.random() * 5).toFixed(1),
      activeSignals: 0,
    },
  };
};

/**
 * Generate dynamic hourly traffic data
 */
const getDynamicHourlyTraffic = () => {
  return Array.from({ length: 24 }, (_, hour) => {
    let baseVehicles = 300;
    if ((hour >= 8 && hour <= 10) || (hour >= 17 && hour <= 19)) {
      baseVehicles = 2000;
    } else if (hour >= 23 || hour <= 5) {
      baseVehicles = 100;
    }
    return {
      hour: `${hour.toString().padStart(2, '0')}:00`,
      vehicles: baseVehicles + Math.floor(Math.random() * 500),
      speed: 60 - (baseVehicles / 50) + Math.floor(Math.random() * 10),
    };
  });
};

/**
 * Simulate an API call to fetch dashboard stats.
 * @returns {Promise<object>}
 */
export const fetchTrafficStats = () =>
  new Promise((resolve) => {
    setTimeout(() => resolve(getDynamicStats()), 400);
  });

/**
 * Simulate an API call for hourly traffic data.
 * @returns {Promise<Array>}
 */
export const fetchHourlyTraffic = () =>
  new Promise((resolve) => {
    setTimeout(() => resolve(getDynamicHourlyTraffic()), 500);
  });

/**
 * Simulate an API call for short-term traffic trend data.
 * @returns {Promise<Array>}
 */
export const fetchTrafficTrend = () =>
  new Promise((resolve) => {
    const now = new Date();
    const trend = Array.from({ length: 10 }, (_, i) => {
      const time = new Date(now.getTime() - (9 - i) * 5 * 60000);
      return {
        time: `${time.getHours()}:${time.getMinutes().toString().padStart(2, '0')}`,
        vehicles: Math.floor(200 + Math.random() * 600),
      };
    });
    setTimeout(() => resolve(trend), 300);
  });
