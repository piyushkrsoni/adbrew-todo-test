import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App';

const makeApi = (overrides = {}) => ({
  fetchTodos: jest.fn().mockResolvedValue([]),
  createTodo: jest.fn().mockResolvedValue({}),
  ...overrides,
});

const addTodo = (text) => {
  userEvent.type(screen.getByLabelText(/todo:/i), text);
  userEvent.click(screen.getByRole('button', { name: /add todo/i }));
};

test('shows todos fetched from the API', async () => {
  const api = makeApi({
    fetchTodos: jest.fn().mockResolvedValue([{ id: '1', description: 'Learn Docker' }]),
  });
  render(<App api={api} />);
  expect(await screen.findByText('Learn Docker')).toBeInTheDocument();
});

test('shows a message when the list cannot be loaded', async () => {
  const api = makeApi({ fetchTodos: jest.fn().mockRejectedValue(new Error('Network error')) });
  render(<App api={api} />);
  expect(await screen.findByRole('alert')).toHaveTextContent('Network error');
});

test('creates a todo, refreshes the list and clears the input', async () => {
  const api = makeApi({
    fetchTodos: jest
      .fn()
      .mockResolvedValueOnce([])
      .mockResolvedValueOnce([{ id: '2', description: 'Write tests' }]),
  });
  render(<App api={api} />);
  await screen.findByText('No todos yet.');

  addTodo('Write tests');

  expect(await screen.findByText('Write tests')).toBeInTheDocument();
  expect(api.createTodo).toHaveBeenCalledWith('Write tests');
  expect(api.fetchTodos).toHaveBeenCalledTimes(2);
  expect(screen.getByLabelText(/todo:/i)).toHaveValue('');
});

test('shows an error next to the form when creating a todo fails', async () => {
  const api = makeApi({ createTodo: jest.fn().mockRejectedValue(new Error('Database unavailable')) });
  render(<App api={api} />);
  await screen.findByText('No todos yet.');

  addTodo('x');

  await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('Database unavailable'));
});

test('does not call the API when the description is blank', async () => {
  const api = makeApi();
  render(<App api={api} />);
  await screen.findByText('No todos yet.');

  userEvent.click(screen.getByRole('button', { name: /add todo/i }));

  expect(await screen.findByRole('alert')).toHaveTextContent('Please enter a description');
  expect(api.createTodo).not.toHaveBeenCalled();
});
