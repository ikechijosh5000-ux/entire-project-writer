const logger = require('../utils/logger');

/**
 * 404 Not Found Handler
 * This middleware should be placed after all route definitions.
 */
exports.notFound = (req, res, next) => {
  res.status(404).json({ message: 'Route not found' });
};

/**
 * Global Error Handler
 * Catches both synchronous and asynchronous errors.
 * Logs the error details using Winston and returns a clean JSON response.
 */
exports.errorHandler = (err, req, res, next) => {
  // Log the full error stack for debugging/monitoring
  logger.error(err.stack || err);

  // Determine appropriate HTTP status code
  const status = err.status || 500;

  // Avoid leaking internal details in production
  const message =
    process.env.NODE_ENV === 'production' && status === 500
      ? 'Internal Server Error'
      : err.message || 'An unexpected error occurred';

  res.status(status).json({ message });
};