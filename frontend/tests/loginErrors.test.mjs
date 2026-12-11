import test from "node:test";
import assert from "node:assert/strict";

import {
  SERVICE_UNAVAILABLE_MESSAGE,
  loginErrorMessage,
} from "../src/utils/loginErrors.js";

test("explains incorrect credentials", () => {
  assert.equal(
    loginErrorMessage(401),
    "The email or password you entered is incorrect.",
  );
});

test("explains a lockout and rounds the wait up to whole minutes", () => {
  assert.equal(
    loginErrorMessage(429, "900"),
    "Too many failed login attempts. Try again in 15 minutes.",
  );
  assert.equal(
    loginErrorMessage(429, "61"),
    "Too many failed login attempts. Try again in 2 minutes.",
  );
  assert.equal(
    loginErrorMessage(429, "30"),
    "Too many failed login attempts. Try again in 1 minute.",
  );
});

test("falls back to a general wait when Retry-After is missing", () => {
  assert.equal(
    loginErrorMessage(429, null),
    "Too many failed login attempts. Try again in a few minutes.",
  );
});

test("treats other failures as the service being unavailable", () => {
  assert.equal(loginErrorMessage(500), SERVICE_UNAVAILABLE_MESSAGE);
});
