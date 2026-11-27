const taskService = require('../services/taskService');
const { validationResult } = require('express-validator');

// Helper to format validation errors
function getValidationErrors(req) {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    const err = new Error('Validation failed');
    err.status = 400;
    err.details = errors.array();
    throw err;
  }
}

exports.createTask = async (req, res, next) => {
  try {
    getValidationErrors(req);
    const task = await taskService.createTask(req.user.id, req.body);
    res.status(201).json(task);
  } catch (err) {
    next(err);
  }
};

exports.getAllTasks = async (req, res, next) => {
  try {
    const result = await taskService.getAllTasks(req.user.id, req.query);
    res.json(result);
  } catch (err) {
    next(err);
  }
};

exports.getTaskById = async (req, res, next) => {
  try {
    const task = await taskService.getTaskById(req.user.id, req.params.id);
    if (!task) {
      const error = new Error('Task not found');
      error.status = 404;
      throw error;
    }
    res.json(task);
  } catch (err) {
    next(err);
  }
};

exports.updateTask = async (req, res, next) => {
  try {
    getValidationErrors(req);
    const updated = await taskService.updateTask(req.user.id, req.params.id, req.body);
    if (!updated) {
      const error = new Error('Task not found');
      error.status = 404;
      throw error;
    }
    res.json(updated);
  } catch (err) {
    next(err);
  }
};

exports.deleteTask = async (req, res, next) => {
  try {
    const deleted = await taskService.deleteTask(req.user.id, req.params.id);
    if (!deleted) {
      const error = new Error('Task not found');
      error.status = 404;
      throw error;
    }
    res.status(204).send();
  } catch (err) {
    next(err);
  }
};