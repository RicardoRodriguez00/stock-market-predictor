export const SERVICE_UNAVAILABLE_MESSAGE =
  "Unable to reach the login service. Make sure the backend is running on port 8000, then try again.";

function formatWait(retryAfterSeconds) {
  const seconds = Number.parseInt(retryAfterSeconds, 10);
  if (!Number.isFinite(seconds) || seconds <= 0) {
    return "a few minutes";
  }
  const minutes = Math.ceil(seconds / 60);
  return minutes === 1 ? "1 minute" : `${minutes} minutes`;
}

// Map a failed /auth/login response to the message shown on the login page.
export function loginErrorMessage(status, retryAfterSeconds) {
  if (status === 401) {
    return "The email or password you entered is incorrect.";
  }
  if (status === 429) {
    return `Too many failed login attempts. Try again in ${formatWait(retryAfterSeconds)}.`;
  }
  return SERVICE_UNAVAILABLE_MESSAGE;
}
