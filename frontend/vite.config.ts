import { defineConfig } from 'vite'
import path from 'node:path'
import react from '@vitejs/plugin-react'
import electron from 'vite-plugin-electron/simple'

export default defineConfig({
  root: path.resolve(__dirname, 'src/renderer'),
  plugins: [
    react(),
    electron({
      main: {
        entry: path.resolve(__dirname, 'src/main/index.ts'),
        vite: {
          build: {
            sourcemap: true,
            minify: false,
            outDir: path.resolve(__dirname, 'dist-electron/main'),
            rollupOptions: {
              external: ['electron']
            }
          }
        }
      },
      preload: {
        input: path.resolve(__dirname, 'src/main/preload.ts'),
        vite: {
          build: {
            sourcemap: true,
            minify: false,
            outDir: path.resolve(__dirname, 'dist-electron/preload')
          }
        }
      },
      renderer: {}
    })
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src/renderer/src'),
      '#': path.resolve(__dirname, 'src/shared')
    }
  },
  build: {
    emptyOutDir: true,
    outDir: path.resolve(__dirname, 'dist')
  }
})
