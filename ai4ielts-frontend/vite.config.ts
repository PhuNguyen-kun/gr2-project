import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';
import { fileURLToPath, URL } from 'node:url';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 3000,
    host: true,
  },
  css: {
    preprocessorOptions: {
      scss: {
        // Use modern Sass module system to avoid @import deprecation warnings.
        // Make variables available globally in all SCSS files.
        additionalData: `@use "@/styles/_variables.scss" as *;\n`,
        // Reduce noise from deprecation warnings in dependencies.
        quietDeps: true,
        // Silence specific Sass deprecation warnings that may still appear
        // depending on the underlying Sass JS API used by tooling.
        silenceDeprecations: ['legacy-js-api', 'import'],
      },
    },
  },
});
