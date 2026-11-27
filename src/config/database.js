const { Sequelize } = require('sequelize');
require('dotenv').config();

// Initialize Sequelize with SQLite (fallback to in‑memory if no DB_PATH)
const sequelize = new Sequelize({
  dialect: 'sqlite',
  storage: process.env.DB_PATH || ':memory:',
  logging: false,
});

module.exports = { sequelize };