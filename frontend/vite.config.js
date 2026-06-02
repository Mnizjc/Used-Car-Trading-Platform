import { defineConfig } from "vite";
// import vueDevTools from "@vitejs/plugin-vue-devtools";
// import vueDevTools from "vite-plugin-vue-devtools"
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [
    // vueDevTools(),
    vue(),
  ],
  server: {
    host: "0.0.0.0",
    // allowHosts: ['laptop'],
    allowedHosts: true,
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true
      }
    }
  }
});

