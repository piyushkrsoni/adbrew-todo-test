import './App.css';
import TodoForm from './components/TodoForm';
import TodoList from './components/TodoList';
import useTodos from './hooks/useTodos';

// `api` is optional. When it is not given, the hook uses the real API.
export function App({ api }) {
  const { todos, loading, error, addTodo } = useTodos(api);

  return (
    <div className="App">
      <div>
        <h1>List of TODOs</h1>
        {loading && <p>Loading...</p>}
        {error && (
          <p role="alert" style={{ color: 'red' }}>
            {error}
          </p>
        )}
        {!loading && <TodoList todos={todos} />}
      </div>
      <div>
        <h1>Create a ToDo</h1>
        <TodoForm onAdd={addTodo} />
      </div>
    </div>
  );
}

export default App;
