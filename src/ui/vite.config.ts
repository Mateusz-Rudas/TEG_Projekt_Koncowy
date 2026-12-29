import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  // Tymczasowy pokaz przez tunel Cloudflare serwuje zbudowaną wersję ("vite preview").
  preview: {
    allowedHosts: [".trycloudflare.com"],
  },
  server: {
    port: 5173,
    // Zapytania /api trafiają do FastAPI, więc nie potrzeba CORS.
    proxy: {
      // Czat w Streamlit; ws, bo Streamlit rozmawia przez WebSocket.
      "/chat": { target: "http://127.0.0.1:8501", ws: true },
      "/api": {
        target: "http://127.0.0.1:8000",
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
