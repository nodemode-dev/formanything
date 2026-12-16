use std::path::PathBuf;

use tauri::{AppHandle, Manager, Runtime};

use crate::engine_start;

const FILE: &str = "titlebar.json";

fn file() -> Option<PathBuf> {
    engine_start::data_folder(std::env::consts::OS, &|name| std::env::var(name).ok(), std::env::home_dir().as_deref()).map(|dir| dir.join(FILE))
}

pub fn desktop_titlebar() -> bool {
    cfg!(target_os = "linux")
        && file()
            .and_then(|path| std::fs::read_to_string(path).ok())
            .and_then(|text| serde_json::from_str::<serde_json::Value>(&text).ok())
            .and_then(|value| value.get("desktop").and_then(|on| on.as_bool()))
            .unwrap_or(false)
}

pub fn decorated() -> bool {
    cfg!(target_os = "macos") || desktop_titlebar()
}

pub fn mode() -> &'static str {
    if cfg!(target_os = "macos") {
        "mac"
    } else if desktop_titlebar() {
        "desktop"
    } else {
        "own"
    }
}

#[tauri::command]
pub fn titlebar_get() -> serde_json::Value {
    serde_json::json!({ "mode": mode(), "desktop": desktop_titlebar(), "setting": cfg!(target_os = "linux") })
}

#[tauri::command]
pub fn titlebar_set<R: Runtime>(app: AppHandle<R>, desktop: bool) -> Result<serde_json::Value, String> {
    if !cfg!(target_os = "linux") {
        return Ok(titlebar_get());
    }
    let path = file().ok_or_else(|| "FormAnything cannot tell where its data folder is.".to_string())?;
    if let Some(dir) = path.parent() {
        std::fs::create_dir_all(dir).map_err(|e| e.to_string())?;
    }
    std::fs::write(&path, format!("{{\"desktop\":{desktop}}}\n")).map_err(|e| e.to_string())?;
    if let Some(window) = app.get_webview_window("main") {
        window.set_decorations(desktop).map_err(|e| e.to_string())?;
    }
    Ok(titlebar_get())
}
