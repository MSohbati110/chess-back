import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate, Trend } from 'k6/metrics';

export const errorRate = new Rate('errors');
export const responseTime = new Trend('response_time');

export const options = {
  scenarios: {
    rps_100: {
      executor: 'constant-arrival-rate',
      rate: 100,
      timeUnit: '1s',
      duration: '1m',
      preAllocatedVUs: 50,
      maxVUs: 200,
      startTime: '0s',
    },

    rps_300: {
      executor: 'constant-arrival-rate',
      rate: 300,
      timeUnit: '1s',
      duration: '1m',
      preAllocatedVUs: 150,
      maxVUs: 600,
      startTime: '1m',
    },

    rps_500: {
      executor: 'constant-arrival-rate',
      rate: 500,
      timeUnit: '1s',
      duration: '1m',
      preAllocatedVUs: 250,
      maxVUs: 1000,
      startTime: '2m',
    },

    rps_800: {
      executor: 'constant-arrival-rate',
      rate: 800,
      timeUnit: '1s',
      duration: '1m',
      preAllocatedVUs: 400,
      maxVUs: 1600,
      startTime: '3m',
    },

    rps_1000: {
      executor: 'constant-arrival-rate',
      rate: 1000,
      timeUnit: '1s',
      duration: '1m',
      preAllocatedVUs: 500,
      maxVUs: 2000,
      startTime: '4m',
    },
  },
  // stages: [
  //   { duration: '30s', target: 100 },
  //   { duration: '1m', target: 100 },
  //   { duration: '30s', target: 500 },540
  //   { duration: '2m', target: 500 },
  //   { duration: '30s', target: 1000 },
  //   { duration: '2m', target: 1000 },
  //   { duration: '30s', target: 0 },
  // ],
  
  thresholds: {
    http_req_duration: ['p(95)<200'],
    http_req_failed: ['rate<0.01'],
    errors: ['rate<0.01'],
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';

export default function () {
  const payload = JSON.stringify({
    message: 'benchmark test',
    timestamp: Date.now(),
    user_id: Math.floor(Math.random() * 10000),
  });

  const params = {
    headers: {
      'Content-Type': 'application/json',
    },
  };

  const response = http.post(
    `${BASE_URL}/api/v1/echo`,
    payload,
    params
  );

  responseTime.add(response.timings.duration);

  const success = check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 200ms': (r) => r.timings.duration < 200,
    'has response body': (r) => r.body.length > 0,
  });

  errorRate.add(!success);

  // sleep(1);
}
