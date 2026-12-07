import { useCallback, useEffect, useState } from 'react';
import { todosApi } from '../api/todos';

// Holds the todo list state and the actions on it, so components stay simple.
// `api` can be replaced (for example in tests) with anything that has
// fetchTodos(signal) and createTodo(description).
export default function useTodos(api = todosApi) {
  const [todos, setTodos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const refresh = useCallback(
    async (signal) => {
      try {
        setTodos(await api.fetchTodos(signal));
        setError(null);
      } catch (err) {
        if (err.name === 'AbortError') return; // component is gone, nothing to update
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [api]
  );

  // Load once on mount; the cleanup cancels the request if the component unmounts.
  useEffect(() => {
    const controller = new AbortController();
    refresh(controller.signal);
    return () => controller.abort();
  }, [refresh]);

  // Create a todo, then fetch the list again from the server (MongoDB is the source of truth).
  // Errors are left to the caller so the form can show them next to the input.
  const addTodo = useCallback(
    async (description) => {
      await api.createTodo(description);
      await refresh();
    },
    [api, refresh]
  );

  return { todos, loading, error, addTodo };
}
