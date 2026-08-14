const request = require('supertest');
const mongoose = require('mongoose');
const app = require('../src/index'); // src/index.js must export the Express app
const User = require('../src/models/User');

describe('Auth Routes', () => {
  const testUser = {
    name: 'Test User',
    email: `test-${Date.now()}@example.com`,
    password: 'Password123!'
  };

  // Clean up after the suite finishes
  afterAll(async () => {
    await User.deleteOne({ email: testUser.email });
    await mongoose.connection.close();
  });

  describe('POST /api/v1/auth/register', () => {
    it('should register a new user and return a JWT', async () => {
      const res = await request(app)
        .post('/api/v1/auth/register')
        .send(testUser);

      expect(res.statusCode).toBe(201);
      expect(res.body).toHaveProperty('token');
      expect(typeof res.body.token).toBe('string');
    });

    it('should not allow duplicate email registration', async () => {
      const res = await request(app)
        .post('/api/v1/auth/register')
        .send(testUser); // same email as previous test

      expect(res.statusCode).toBe(409);
      expect(res.body).toHaveProperty('message', 'Email already in use');
    });

    it('should validate request body', async () => {
      const res = await request(app)
        .post('/api/v1/auth/register')
        .send({ name: '', email: 'invalid', password: '123' });

      expect(res.statusCode).toBe(400);
      expect(res.body).toHaveProperty('errors');
      expect(Array.isArray(res.body.errors)).toBe(true);
    });
  });

  describe('POST /api/v1/auth/login', () => {
    it('should login with correct credentials and return a JWT', async () => {
      const res = await request(app)
        .post('/api/v1/auth/login')
        .send({ email: testUser.email, password: testUser.password });

      expect(res.statusCode).toBe(200);
      expect(res.body).toHaveProperty('token');
    });

    it('should reject login with wrong password', async () => {
      const res = await request(app)
        .post('/api/v1/auth/login')
        .send({ email: testUser.email, password: 'wrongPassword' });

      expect(res.statusCode).toBe(401);
      expect(res.body).toHaveProperty('message', 'Invalid credentials');
    });

    it('should reject login for non‑existent user', async () => {
      const res = await request(app)
        .post('/api/v1/auth/login')
        .send({ email: 'nonexistent@example.com', password: 'any' });

      expect(res.statusCode).toBe(401);
      expect(res.body).toHaveProperty('message', 'Invalid credentials');
    });
  });
});