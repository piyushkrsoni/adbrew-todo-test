export default function TodoList({ todos }) {
  if (todos.length === 0) return <p>No todos yet.</p>;
  return (
    <ul style={{ listStyle: 'none', padding: 0 }}>
      {todos.map((todo) => (
        <li key={todo.id}>{todo.description}</li>
      ))}
    </ul>
  );
}
