const jwt = require('jsonwebtoken');
const User = require('../models/User');

/**
 * Middleware to protect routes.
 * Looks for a JWT in the Authorization header (Bearer token).
 * If valid, loads the user (without password) and attaches it to req.user.
 */
exports.protect = async (req, res, next) => {
  let token;

  // Check for token in Authorization header
  if (
    req.headers.authorization &&
    req.headers.authorization.startsWith('Bearer')
  ) {
    token = req.headers.authorization.split(' ')[1];
  }

  // No token -> unauthorized
  if (!token) {
    return res.status(401).json({ message: 'Not authorized, token missing' });
  }

  try {
    // Verify token
    const decoded = jwt.verify(token, process.env.JWT_SECRET);

    // Attach user to request (exclude password)
    req.user = await User.findById(decoded.id).select('-password');

    // If user no longer exists (e.g., deleted)
    if (!req.user) {
      return res
        .status(401)
        .json({ message: 'Not authorized, user no longer exists' });
    }

    next();
  } catch (err) {
    // Token invalid or expired
    return res
      .status(401)
      .json({ message: 'Not authorized, token invalid or expired' });
  }
};

/**
 * Middleware to restrict access based on user roles.
 * Pass allowed roles as arguments, e.g., authorize('admin', 'manager')
 */
exports.authorize = (...roles) => {
  return (req, res, next) => {
    // protect middleware should have run before this,
    // so req.user is guaranteed to exist.
    if (!req.user || !roles.includes(req.user.role)) {
      return res
        .status(403)
        .json({ message: 'Forbidden: insufficient permissions' });
    }
    next();
  };
};