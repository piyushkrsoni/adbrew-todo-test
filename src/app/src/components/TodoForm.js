import { useState } from 'react';
import config from '../config';

export default function TodoForm({ onAdd }) {
  const [description, setDescription] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!description.trim()) {
      setError('Please enter a description');
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      await onAdd(description);
      setDescription('');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <div>
        <label htmlFor="todo">ToDo: </label>
        <input
          id="todo"
          type="text"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          maxLength={config.maxDescriptionLength}
          disabled={submitting}
        />
      </div>
      <div style={{ marginTop: '5px' }}>
        <button type="submit" disabled={submitting}>
          {submitting ? 'Adding...' : 'Add ToDo!'}
        </button>
      </div>
      {error && (
        <p role="alert" style={{ color: 'red' }}>
          {error}
        </p>
      )}
    </form>
  );
}
