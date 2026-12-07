import { ApiError, request } from './client';

const respond = (status, body) =>
  Promise.resolve({ ok: status >= 200 && status < 300, status, json: () => Promise.resolve(body) });

beforeEach(() => {
  global.fetch = jest.fn();
});

test('returns the parsed body on success', async () => {
  global.fetch.mockReturnValue(respond(200, [{ id: '1' }]));
  await expect(request('/todos/')).resolves.toEqual([{ id: '1' }]);
});

test('uses the "error" message sent by the API', async () => {
  global.fetch.mockReturnValue(respond(400, { error: 'description is required' }));
  await expect(request('/todos/')).rejects.toMatchObject({
    message: 'description is required',
    status: 400,
  });
});

test('falls back to the "detail" message used by DRF', async () => {
  global.fetch.mockReturnValue(respond(415, { detail: 'Unsupported media type' }));
  await expect(request('/todos/')).rejects.toMatchObject({ message: 'Unsupported media type' });
});

test('turns a network failure into a friendly ApiError', async () => {
  global.fetch.mockRejectedValue(new TypeError('Failed to fetch'));
  const error = await request('/todos/').catch((e) => e);
  expect(error).toBeInstanceOf(ApiError);
  expect(error.message).toMatch(/network error/i);
});

test('reports a timeout when the request takes too long', async () => {
  global.fetch.mockImplementation(
    (url, { signal }) =>
      new Promise((resolve, reject) => {
        signal.addEventListener('abort', () => {
          const err = new Error('aborted');
          err.name = 'AbortError';
          reject(err);
        });
      })
  );
  await expect(request('/todos/', { timeoutMs: 10 })).rejects.toMatchObject({
    message: 'Request timed out',
  });
});
