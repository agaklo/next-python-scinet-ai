import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  use: {
    baseURL: "http://localhost:3000",
    headless: false,
  },
  webServer: [
    {
      command: "python -m fastapi run main.py --port 8000",
      cwd: "../../backend",
      url: "http://127.0.0.1:8000/",
      reuseExistingServer: true,
      timeout: 120_000,
    },
    {
      command: "npm run dev",
      url: "http://localhost:3000",
      reuseExistingServer: true,
      timeout: 120_000,
    },
  ],
});
