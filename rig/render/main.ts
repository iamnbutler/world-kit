// The render page (index.html): the rig with one scene per kit piece (pieces.ts). `make preview PIECE=…` opens
// it at a piece; render.ts and the review sheets drive it headless.
import './pieces';
await import('../src/main');
