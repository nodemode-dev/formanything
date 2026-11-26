# FormStarter window · HASHOUT log

Why the window is the way it is. Newest entry first.

## A strict compiler from the first commit · 0.1.0 (tsconfig.json)

The options are FormCAD's (ES2022, bundler resolution, `strict`, `isolatedModules`, no emit, `vite/client` types) plus four the shared dock module is already compiled with before each of its versions is cut: `noImplicitReturns`, `noImplicitOverride`, `noUnusedLocals` and `noUnusedParameters`. A new app starts small, so it is cheapest to start strict; the dock folder passes them unchanged, so turning them on costs the template nothing.

## The window's dependencies are FormCAD's, minus everything about CAD · 0.1.0 (package.json, package-lock.json)

The template pins the eight packages the brief names at the versions FormCAD 0.31.0 pins: Vite 8.3.5, TypeScript 7.0.2, the Tauri 2 API 2.12.4 and command line 2.11.4, Inter and JetBrains Mono 5.3.0 from Fontsource, and xterm 6.0.0 with its fit addon 0.11.0, which the shared dock's terminal needs. Nothing else: no test runner (the family writes no tests until the owner asks), no dialog plugin (the starter opens no files), no icon library. The lock file was written by `npm install` with Node 22. Every installed package is MIT, ISC, BSD, 0BSD, Apache-2.0 or OFL-1.1 for the fonts, except `lightningcss`, which Vite pulls in as its CSS minifier: it is MPL-2.0, used unedited at build time and never shipped in the window.
