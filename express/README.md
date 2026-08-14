# Express Mongo API

A **production‑ready** RESTful API built with **Node.js**, **Express**, and **MongoDB**.  
The project follows a clean MVC structure, includes JWT authentication, input validation, centralized error handling, logging, security hardening, and is ready for Docker, CI/CD, and testing.

---

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Running the Application](#running-the-application)
- [API Overview](#api-overview)
- [Testing](#testing)
- [Logging](#logging)
- [Docker Support](#docker-support)
- [Linting & Formatting](#linting--formatting)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

---

## Features

- **Modular MVC architecture** (`controllers`, `routes`, `services`, `models`)
- **MongoDB** integration via **Mongoose**
- **JWT authentication** with role‑based access control (`user`, `admin`)
- **Password hashing** with `bcryptjs`
- **Input validation** using `express-validator`
- **Security**: Helmet, CORS, rate limiting (can be added), environment‑based config
- **Logging**: Winston for application logs + Morgan request tracing
- **Centralized error handling** (`errorHandler` middleware)
- **Docker** ready (`Dockerfile` + `docker‑compose.yml`)
- **Testing** with Jest & Supertest
- **Scripts** for dev, lint, test, and production start

---

## Prerequisites

- **Node.js** (v20 LTS recommended)
- **npm** (v9+)
- **MongoDB** (local or remote)
- (Optional) **Docker** & **Docker Compose** for containerised deployment

---

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/express-mongo-api.git
cd express-mongo-api

# Install dependencies
npm install
```

---

## Environment Variables

Create a `.env` file at the project root (you can copy from `.env.example`):

```dotenv
PORT=3000
MONGO_URI=mongodb://localhost:27017/express_api
JWT_SECRET=your_jwt_secret_key
JWT_EXPIRES_IN=1d
BCRYPT_SALT_ROUNDS=10
```

- **PORT** – Port the API will listen on.  
- **MONGO_URI** – MongoDB connection string.  
- **JWT_SECRET** – Secret key for signing JWTs (keep it safe!).  
- **JWT_EXPIRES_IN** – Token expiry (e.g., `1d`, `12h`).  
- **BCRYPT_SALT_ROUNDS** – Number of salt rounds for password hashing.

---

## Running the Application

### Development (with hot‑reload)

```bash
npm run dev
```

### Production

```bash
npm start
```

The API will be available at `http://localhost:<PORT>/api/v1`.

---

## API Overview

All endpoints are prefixed with `/api/v1`.

### Auth (`/auth`)

| Method | Endpoint          | Description                     | Public |
|--------|-------------------|---------------------------------|--------|
| POST   | `/auth/register`  | Register a new user             | ✅ |
| POST   | `/auth/login`     | Authenticate and receive JWT    | ✅ |

**Request body (register)**

```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securePass123"
}
```

**Response**

```json
{
  "token": "<jwt>"
}
```

### Users (`/users`)

| Method | Endpoint          | Description                     | Roles |
|--------|-------------------|---------------------------------|-------|
| GET    | `/users/me`       | Get own profile                 | user, admin |
| GET    | `/users`          | List all users (admin only)     | admin |
| DELETE | `/users/:id`      | Delete a user (admin only)      | admin |

All protected routes require the `Authorization: Bearer <token>` header.

---

## Testing

Tests are written with **Jest** and **Supertest**.

```bash
npm test
```

> **Note:** The test suite expects a running MongoDB instance. You can spin up a temporary DB with Docker:

```bash
docker compose up -d mongo
```

---

## Logging

- **Winston** writes JSON logs to `logs/combined.log` and error logs to `logs/error.log`.
- **Morgan** streams HTTP request logs into Winston (`logger.stream`).

You can adjust log levels and transports in `src/utils/logger.js`.

---

## Docker Support

### Build & Run

```bash
docker compose up --build
```

- The API runs in a lightweight `node:20-alpine` container.
- MongoDB runs in an official `mongo:7.0` container with persistent volume `mongo-data`.

### Production Deployment

```bash
docker compose -f docker-compose.yml up -d
```

Expose port `3000` (or change `PORT` in `.env`) and configure environment variables via `.env` or Docker secrets.

---

## Linting & Formatting

```bash
npm run lint
```

The project uses **ESLint** with the recommended configuration. Feel free to extend the rules to match your team's style guide.

---

## Project Structure

```
express-mongo-api/
├─ src/
│  ├─ models/          # Mongoose schemas (User)
│  ├─ routes/          # Express routers (auth, users, index)
│  ├─ middleware/      # auth, error handling, etc.
│  ├─ utils/           # logger, helpers
│  └─ index.js         # App entry point
├─ tests/               # Jest + Supertest suites
├─ logs/                # Generated log files
├─ Dockerfile
├─ docker-compose.yml
├─ .env.example
├─ package.json
└─ README.md
```

---

## Contributing

1. Fork the repository  
2. Create a feature branch (`git checkout -b feat/awesome-feature`)  
3. Commit your changes (`git commit -m "feat: add awesome feature"`)  
4. Push to the branch (`git push origin feat/awesome-feature`)  
5. Open a Pull Request  

Please ensure that new code includes tests and passes linting.

---

## License

MIT © Your Name  

--- 

**Happy coding!** 🚀