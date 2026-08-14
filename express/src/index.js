require('dotenv').config();

const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');

const routes = require('./routes');
const { errorHandler, notFound } = require('./middleware/errorHandler');
const logger = require('./utils/logger');

const app = express();

// Middleware
app.use(helmet());
app.use(cors());
app.use(express.json());

// Morgan logs go through Winston
app.use(morgan('combined', { stream: logger.stream }));

// API Routes
app.use('/api/v1', routes);

// 404 & Global Error Handler
app.use(notFound);
app.use(errorHandler);

// Server & DB Init
const PORT = process.env.PORT || 3000;
const MONGO_URI = process.env.MONGO_URI;

const startServer = async () => {
  try {
    await mongoose.connect(MONGO_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });
    logger.info('✅ MongoDB connected');

    app.listen(PORT, () => {
      logger.info(`🚀 Server running on port ${PORT}`);
    });
  } catch (err) {
    logger.error('❌ Failed to connect to MongoDB', err);
    process.exit(1);
  }
};

if (require.main === module) {
  startServer();
}

module.exports = app;