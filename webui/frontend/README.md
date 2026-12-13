# Frontend

`src/` was regenerated from the shipped `static/` bundle, so a build matches what is running.
Edit `src/`, never `static/`. CSS changes go in `src/overrides.css`. Build: `NODE_TOOLS=/opt/npm-tools/node_modules node build.mjs` (or `npm i && npm run build`).

`src-old/` is the outdated JSX source. It is not built (it lacks `Viewer` and `lib/back`).
