# Tauri icons

`tauri.conf.json` references `icons/icon.png`. Generate the full icon set with:

```bash
npm run tauri icon path/to/source-1024.png
```

This directory is intentionally a placeholder so the web build (`npm run build`,
Vite only) does not require the icon set. The Rust/Tauri toolchain is NOT needed
to build or verify the standalone web app.
