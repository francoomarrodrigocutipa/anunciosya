import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  fullyParallel: false,
  workers: 1,
  forbidOnly: true,
  retries: 0,
  reporter: [["list"], ["html", { open: "never" }]],
  outputDir: "test-results",
  use: {
    baseURL: "http://127.0.0.1:4173",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "retain-on-failure",
  },
  projects: [
    {
      name: "chromium-desktop",
      use: {
        ...devices["Desktop Chrome"],
        viewport: { width: 1440, height: 900 },
      },
    },
    {
      name: "chromium-mobile",
      use: {
        ...devices["Pixel 5"],
      },
    },
    {
      name: "chromium-tablet",
      use: {
        ...devices["iPad Mini"],
        browserName: "chromium",
      },
    },
  ],
  webServer: [
    {
      command:
        "powershell -NoProfile -ExecutionPolicy Bypass -File ../backend/scripts/start-e2e-backend.ps1 -Port 8001 -FrontendOrigin http://127.0.0.1:4173",
      url: "http://127.0.0.1:8001/api/v1/health",
      reuseExistingServer: false,
      timeout: 120_000,
    },
    {
      command:
        "powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start-e2e-frontend.ps1 -Port 4173 -ApiBaseUrl http://127.0.0.1:8001/api/v1",
      url: "http://127.0.0.1:4173/anuncios",
      reuseExistingServer: false,
      timeout: 120_000,
    },
  ],
});
