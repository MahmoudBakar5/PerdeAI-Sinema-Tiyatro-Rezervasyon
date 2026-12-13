import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const BACKEND = "127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": { target: `http://${BACKEND}` },
      "/ws": { target: `ws://${BACKEND}`, ws: true },
    },
  },
  build: {
    chunkSizeWarningLimit: 600,
    rollupOptions: {
      output: { manualChunks: { hareket: ["framer-motion"] } },
    },
  },
});
