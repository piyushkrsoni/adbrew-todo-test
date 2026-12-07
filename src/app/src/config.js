// All tunable values live here and come from environment variables
// (Create React App exposes the ones that start with REACT_APP_).
// Note: they are read when the dev server starts, so restart the `app`
// container after changing them.
const toInt = (value, fallback) => {
  const n = parseInt(value, 10);
  return Number.isNaN(n) ? fallback : n;
};

const config = Object.freeze({
  apiBaseUrl: process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000',
  todosPath: process.env.REACT_APP_TODOS_PATH || '/todos/',
  maxDescriptionLength: toInt(process.env.REACT_APP_MAX_DESCRIPTION_LENGTH, 500),
  requestTimeoutMs: toInt(process.env.REACT_APP_REQUEST_TIMEOUT_MS, 8000),
});

export default config;
