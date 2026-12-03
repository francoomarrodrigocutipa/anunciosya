import "@testing-library/jest-dom/vitest";

import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

afterEach(() => {
  cleanup();
  document.cookie = "anunciosya_csrf=; Max-Age=0; path=/";
  window.localStorage?.clear();
  window.sessionStorage?.clear();
});
