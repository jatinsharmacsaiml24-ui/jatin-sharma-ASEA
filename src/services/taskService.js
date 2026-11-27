const Task = require('../models/taskModel');
const { Op } = require('sequelize');

/**
 * Create a new task for a specific user.
 */
async function createTask(userId, data) {
  const task = await Task.create({ ...data, userId });
  return task;
}

/**
 * Retrieve tasks for a user with optional filters, pagination, and sorting.
 */
async function getAllTasks(userId, query) {
  const {
    page = 1,
    limit = 10,
    status,
    priority,
    search,
    sortBy = 'deadline',
    sortOrder = 'ASC',
  } = query;

  const where = { userId };
  if (status) where.status = status;
  if (priority) where.priority = priority;
  if (search) {
    where[Op.or] = [
      { title: { [Op.iLike]: `%${search}%` } },
      { description: { [Op.iLike]: `%${search}%` } },
    ];
  }

  const offset = (page - 1) * limit;
  const { rows, count } = await Task.findAndCountAll({
    where,
    limit: Number(limit),
    offset,
    order: [[sortBy, sortOrder.toUpperCase()]],
  });

  return {
    tasks: rows,
    pagination: {
      total: count,
      page: Number(page),
      limit: Number(limit),
      totalPages: Math.ceil(count / limit),
    },
  };
}

/**
 * Get a single task by id ensuring it belongs to the user.
 */
async function getTaskById(userId, taskId) {
  const task = await Task.findOne({ where: { id: taskId, userId } });
  return task;
}

/**
 * Update a task belonging to a user.
 */
async function updateTask(userId, taskId, data) {
  const task = await Task.findOne({ where: { id: taskId, userId } });
  if (!task) return null;
  await task.update(data);
  return task;
}

/**
 * Delete a task belonging to a user.
 */
async function deleteTask(userId, taskId) {
  const deleted = await Task.destroy({ where: { id: taskId, userId } });
  return deleted; // returns number of rows deleted
}

module.exports = {
  createTask,
  getAllTasks,
  getTaskById,
  updateTask,
  deleteTask,
};