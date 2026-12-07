import config from '../config';

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

// All HTTP calls go through here, so timeout and errors are handled in one place.
export async function request(path, { signal, timeoutMs = config.requestTimeoutMs, ...options } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  // Also stop if the caller cancels (for example on unmount).
  if (signal) {
    signal.addEventListener('abort', () => controller.abort(), { once: true });
  }

  try {
    const res = await fetch(`${config.apiBaseUrl}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      ...options,
      signal: controller.signal,
    });
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      // Our API sends {"error": "..."}, DRF errors send {"detail": "..."}.
      const message = (data && (data.error || data.detail)) || `Request failed (${res.status})`;
      throw new ApiError(message, res.status);
    }
    return data;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err.name === 'AbortError') {
      if (signal && signal.aborted) throw err; // cancelled by the caller
      throw new ApiError('Request timed out', 0);
    }
    throw new ApiError('Network error, please check your connection', 0);
  } finally {
    clearTimeout(timer);
  }
}
