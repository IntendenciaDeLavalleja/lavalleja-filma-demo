// @ts-check
import { defineConfig } from "astro/config";
import react from "@astrojs/react";
import tailwindcss from "@tailwindcss/vite";
// https://astro.build/config
export default defineConfig({
  output: "static",
  site: process.env.SITE_URL?.trim() || undefined,
  // The local Flask proxy also serves paths without a trailing slash.
  trailingSlash: "ignore",
  prefetch: {
    prefetchAll: false,
    defaultStrategy: "hover",
  },
  devToolbar: {
    enabled: false,
  },
  integrations: [react()],
  vite: {
    plugins: [tailwindcss()],
    server: {
      proxy: {
        '/api': 'http://127.0.0.1:5000',
        '/auth': 'http://127.0.0.1:5000',
      },
    },
  },
});
