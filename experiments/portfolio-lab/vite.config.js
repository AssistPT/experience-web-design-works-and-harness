import { resolve } from 'node:path';
import { defineConfig } from 'vite';

const root = import.meta.dirname;

export default defineConfig({
  base: './',
  build: {
    rollupOptions: {
      input: {
        main: resolve(root, 'index.html'),
        review: resolve(root, 'refinement/strata/bench/review.html'),
        c1: resolve(root, 'c1-editorial-gravity/index.html'),
        c2: resolve(root, 'c2-tactile-memory/index.html'),
        c3: resolve(root, 'c3-split-reality/index.html'),
        c4: resolve(root, 'c4-substrata-strata/index.html'),
        c5: resolve(root, 'c5-live-ink-npr/index.html')
      }
    }
  }
});
