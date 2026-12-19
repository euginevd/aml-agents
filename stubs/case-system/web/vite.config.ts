import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In dev, the API is the local stub server (uv run aml-stubs). The built app is served by that server too.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { "/case-system": "http://127.0.0.1:8100" },
  },
});
