import { useCallback, useEffect, useState } from 'react';
import { todosApi } from '../api/todos';

// Keeps the todo list and its actions, so components stay simple.
// `api` can be replaced in tests (it needs fetchTodos and createTodo).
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
        if (err.name === 'AbortError') return; // request cancelled, nothing to update
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [api]
  );

  // Load once on mount. The cleanup cancels the request on unmount.
  useEffect(() => {
    const controller = new AbortController();
    refresh(controller.signal);
    return () => controller.abort();
  }, [refresh]);

  // Create a todo, then reload the list (MongoDB is the source of truth).
  // Errors go to the caller, so the form can show them.
  const addTodo = useCallback(
    async (description) => {
      await api.createTodo(description);
      await refresh();
    },
    [api, refresh]
  );

  return { todos, loading, error, addTodo };
}
