import config from '../config';
import { request } from './client';

export const fetchTodos = (signal) => request(config.todosPath, { signal });

export const createTodo = (description) =>
  request(config.todosPath, {
    method: 'POST',
    body: JSON.stringify({ description }),
  });

// The set of calls the UI needs. The hook depends on this shape, not on fetch.
export const todosApi = { fetchTodos, createTodo };
