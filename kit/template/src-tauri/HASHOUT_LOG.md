# HASHOUT_LOG · shell (src-tauri/)

Living record of decisions and removed context for the desktop shell, newest first. Read before editing.

## The crate: FormCAD's dependencies, the starter's name and version · 0.2.0 (Cargo.toml)

`Cargo.toml` is FormCAD's with the package named `formstarter`, version `0.1.0` (the template's version, one of the version sites contract section 7 lists), and two things taken out that served FormCAD's documents: the `NSDocumentController` feature of `objc2-app-kit` (recent documents in the Dock menu) and `objc2-foundation` (file URLs for opened documents). What is kept and why: Tauri 2 with `macos-private-api` (the transparent rounded splash), the shell plugin (starting the engine as a child and reading its output), the dialog plugin (the shell's own error messages when the engine is missing or fails), single-instance (a second launch shows the first window), `regex` (reading the engine's port and window key from its output), `serde` and `serde_json` (the remembered window place), `windows-sys` on Windows (the job object that ends the engine with the shell) and `objc2` with `objc2-app-kit` on macOS (window alpha for the hidden reveal and the traffic-light inset). The release profile is FormCAD's. Licences: every crate here is MIT or Apache-2.0, as in FormCAD.
