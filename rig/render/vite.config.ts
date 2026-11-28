// The render page: the rig with one scene per kit piece (piece:<name>), for render.ts and the review sheets.
import { defineConfig } from 'vite';
import { join } from 'node:path';
import { rigConfig, REPO } from '../vite';
export default defineConfig(rigConfig({ publicDir: join(REPO, 'rig/public') }));
