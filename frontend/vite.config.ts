import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";


// Configure the React development server.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "API_");

  return {
    plugins: [react()],

    server: {
      port: 5173,
      strictPort: true,

      // Forward API requests to the FastAPI backend.
      proxy: {
        "/api": {
          target:
            env.API_PROXY_TARGET || "http://127.0.0.1:8000",

          changeOrigin: true,
        },
      },
    },
  };
});