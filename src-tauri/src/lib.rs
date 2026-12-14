#[cfg(target_os = "linux")]
mod desktop_entry;
mod engine_start;
mod packaged;
mod reveal;
#[cfg(target_os = "linux")]
mod system_wayland;
mod traffic_lights;
mod ui_scale;
#[cfg(windows)]
mod win_job;

use std::io::{BufRead, BufReader};
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::time::Duration;

use tauri::{Manager, RunEvent, WebviewUrl, WebviewWindowBuilder, WindowEvent};
use tauri_plugin_dialog::DialogExt;
use tauri_plugin_shell::ShellExt;

#[cfg(windows)]
use std::os::windows::process::CommandExt;

#[cfg(windows)]
const CREATE_NO_WINDOW: u32 = 0x0800_0000;

const DEV_URL: &str = "http://localhost:6269";
const DEV_URL_ENV: &str = "FORMANYTHING_DEV_URL";
const SIDECAR_ENV: &str = "FORMANYTHING_SIDECAR";
const PORT_ENV: &str = "FORMANYTHING_PORT";
const KEY_STDOUT_ENV: &str = "FORMANYTHING_WINDOW_KEY_STDOUT";
const ADDRESS_LINE: &str = r"formanything-engine: http://127\.0\.0\.1:(\d+)";
const KEY_LINE: &str = r"formanything-window-key: ([A-Za-z0-9_-]{32,})";
const TITLE: &str = "FormAnything";
const FALLBACK_SIZE: (f64, f64) = (1280.0, 820.0);
const MIN_SIZE: (f64, f64) = (960.0, 620.0);
const SCREEN_FRACTION: f64 = 0.85;

struct Backend(Mutex<Option<Child>>);
struct Engine(Mutex<String>);

#[tauri::command]
fn engine_url(engine: tauri::State<Engine>) -> String {
    engine.0.lock().map(|url| url.clone()).unwrap_or_default()
}

fn kill_backend(handle: &tauri::AppHandle) {
    let state = handle.state::<Backend>();
    let child = state.0.lock().ok().and_then(|mut slot| slot.take());
    if let Some(mut child) = child {
        #[cfg(unix)]
        {
            let pid = child.id().to_string();
            let signal = |sig: &str| {
                std::process::Command::new("kill")
                    .args([sig, pid.as_str()])
                    .stdout(std::process::Stdio::null())
                    .stderr(std::process::Stdio::null())
                    .status()
                    .is_ok_and(|s| s.success())
            };
            if signal("-TERM") {
                for _ in 0..30 {
                    std::thread::sleep(Duration::from_millis(50));
                    if matches!(child.try_wait(), Ok(Some(_))) {
                        return;
                    }
                }
            }
        }
        #[cfg(windows)]
        win_job::end();
        let _ = child.kill();
        let _ = child.wait();
    }
}

fn focus_main(handle: &tauri::AppHandle) {
    if let Some(window) = handle.get_webview_window("main") {
        let _ = window.unminimize();
        let _ = window.show();
        let _ = window.set_focus();
    }
}

#[allow(deprecated)]
fn open_outside(handle: &tauri::AppHandle, target: &tauri::Url) {
    let outward = match target.scheme() {
        "http" | "https" => target.host().is_some(),
        "mailto" => true,
        _ => false,
    };
    if outward {
        let _ = handle.shell().open(target.as_str(), None);
    }
}

fn open_main(handle: &tauri::AppHandle, url: &str, key: Option<&str>) -> bool {
    let Ok(parsed) = url.parse() else { return false };
    *handle.state::<Engine>().0.lock().unwrap() = url.trim_end_matches('/').to_string();
    let (width, height) = handle
        .primary_monitor()
        .ok()
        .flatten()
        .map(|monitor| {
            let logical = monitor.size().to_logical::<f64>(monitor.scale_factor());
            (
                (logical.width * SCREEN_FRACTION).max(MIN_SIZE.0),
                (logical.height * SCREEN_FRACTION).max(MIN_SIZE.1),
            )
        })
        .unwrap_or(FALLBACK_SIZE);
    let built = WebviewWindowBuilder::new(handle, "main", WebviewUrl::External(parsed))
        .title(TITLE)
        .visible(reveal::BUILD_VISIBLE)
        .background_color(reveal::BACKGROUND)
        .inner_size(width, height)
        .min_inner_size(MIN_SIZE.0, MIN_SIZE.1)
        .center()
        .disable_drag_drop_handler();
    let origin = url.trim_end_matches('/').to_string();
    let built = built
        .on_navigation({
            let handle = handle.clone();
            let home = origin.clone();
            move |target| {
                if target.scheme() == "about" || target.origin().ascii_serialization() == home {
                    return true;
                }
                open_outside(&handle, target);
                false
            }
        })
        .on_new_window({
            let handle = handle.clone();
            move |target, _features| {
                open_outside(&handle, &target);
                tauri::webview::NewWindowResponse::Deny
            }
        });
    let built = match key {
        Some(value) => built.initialization_script(format!("if (window.location.origin === {origin:?}) {{ window.__FORMANYTHING_WINDOW_KEY = {value:?}; }}")),
        None => built,
    };
    #[cfg(target_os = "macos")]
    let built = built.title_bar_style(tauri::TitleBarStyle::Overlay).hidden_title(true);
    let built = built
        .on_page_load(|window, payload| {
            ui_scale::apply(window.as_ref());
            if matches!(payload.event(), tauri::webview::PageLoadEvent::Finished) {
                traffic_lights::place(&window.as_ref().window());
            }
        })
        .build();
    match built {
        Ok(window) => {
            reveal::conceal(&window);
            traffic_lights::place(&window.as_ref().window());
            true
        }
        Err(_) => false,
    }
}

fn engine_exit_code(handle: &tauri::AppHandle) -> Option<i32> {
    let state = handle.state::<Backend>();
    let mut waited = Duration::ZERO;
    while waited < engine_start::EXIT_WAIT {
        if let Ok(mut slot) = state.0.lock() {
            let seen = slot.as_mut().map(|child| child.try_wait());
            match seen {
                Some(Ok(Some(status))) => return status.code(),
                Some(Ok(None)) => {}
                _ => return None,
            };
        }
        std::thread::sleep(engine_start::EXIT_STEP);
        waited += engine_start::EXIT_STEP;
    }
    None
}

fn engine_failed(handle: &tauri::AppHandle, failure: engine_start::Failure, tail: &engine_start::Tail) {
    let failure = match failure {
        engine_start::Failure::Stopped(None) => engine_start::Failure::Stopped(engine_exit_code(handle)),
        other => other,
    };
    let text = engine_start::message(&failure, &tail.lines(), engine_start::engine_log().as_deref());
    let _ = handle
        .dialog()
        .message(text)
        .title(engine_start::APP)
        .kind(tauri_plugin_dialog::MessageDialogKind::Error)
        .blocking_show();
    kill_backend(handle);
    handle.exit(1);
}

fn forward_lines<R: std::io::Read + Send + 'static>(stream: R, tx: tauri::async_runtime::Sender<String>) {
    std::thread::spawn(move || {
        for line in BufReader::new(stream).split(b'\n') {
            let Ok(bytes) = line else { break };
            let _ = tx.blocking_send(String::from_utf8_lossy(&bytes).into_owned());
        }
    });
}

fn start_engine(program: &std::path::Path) -> std::io::Result<(Child, tauri::async_runtime::Receiver<String>)> {
    let mut command = Command::new(program);
    command
        .env(PORT_ENV, "0")
        .env(KEY_STDOUT_ENV, "1")
        .env(engine_start::SHELL_ENV, std::process::id().to_string())
        .env("PYTHONUNBUFFERED", "1")
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    if let Some(path) = packaged::launcher() {
        command.env(packaged::LAUNCHER_ENV, path);
    }
    #[cfg(windows)]
    command.creation_flags(CREATE_NO_WINDOW);
    let mut child = command.spawn()?;
    #[cfg(windows)]
    win_job::hold(&child);
    let (tx, rx) = tauri::async_runtime::channel::<String>(64);
    if let Some(stdout) = child.stdout.take() {
        forward_lines(stdout, tx.clone());
    }
    if let Some(stderr) = child.stderr.take() {
        forward_lines(stderr, tx);
    }
    Ok((child, rx))
}

async fn read_port(
    mut rx: tauri::async_runtime::Receiver<String>,
    tail: &mut engine_start::Tail,
) -> Result<(u16, Option<String>), engine_start::Failure> {
    let pattern = regex::Regex::new(ADDRESS_LINE).unwrap();
    let key_pattern = regex::Regex::new(KEY_LINE).unwrap();
    let mut key: Option<String> = None;
    let mut port: Option<u16> = None;
    let mut waiting = engine_start::Wait::Address;
    let (tick, mut timer) = tauri::async_runtime::channel::<()>(1);
    std::thread::spawn(move || {
        std::thread::sleep(engine_start::Wait::Address.limit());
        let _ = tick.blocking_send(());
    });
    loop {
        let next: Result<Option<String>, ()> = std::future::poll_fn(|cx| match timer.poll_recv(cx) {
            std::task::Poll::Ready(_) => std::task::Poll::Ready(Err(())),
            std::task::Poll::Pending => rx.poll_recv(cx).map(Ok),
        })
        .await;
        let text = match next {
            Err(()) => return Err(engine_start::Failure::TimedOut(waiting)),
            Ok(None) => return Err(engine_start::Failure::Stopped(None)),
            Ok(Some(text)) => text,
        };
        tail.push(&text);
        if key.is_none() {
            key = key_pattern.captures(&text).map(|found| found[1].to_string());
        }
        if port.is_none() {
            port = pattern.captures(&text).and_then(|found| found[1].parse::<u16>().ok());
            if port.is_some() && key.is_none() {
                let (key_tick, key_timer) = tauri::async_runtime::channel::<()>(1);
                std::thread::spawn(move || {
                    std::thread::sleep(engine_start::Wait::Key.limit());
                    let _ = key_tick.blocking_send(());
                });
                timer = key_timer;
                waiting = engine_start::Wait::Key;
            }
        }
        if let (Some(found), true) = (port, key.is_some()) {
            tauri::async_runtime::spawn(async move { while rx.recv().await.is_some() {} });
            return Ok((found, key));
        }
    }
}

fn single_instance() -> tauri::plugin::TauriPlugin<tauri::Wry> {
    let plugin = tauri_plugin_single_instance::Builder::<tauri::Wry>::new().callback(|app, _args, _cwd| focus_main(app));
    #[cfg(target_os = "linux")]
    let plugin = {
        let folder = engine_start::data_folder(std::env::consts::OS, &|name| std::env::var(name).ok(), std::env::home_dir().as_deref()).unwrap_or_default();
        let absolute = if folder.is_absolute() { folder } else { std::env::current_dir().unwrap_or_default().join(folder) };
        let folder = std::fs::canonicalize(&absolute).unwrap_or(absolute);
        let hash = folder.to_string_lossy().bytes().fold(0xcbf29ce484222325u64, |h, b| (h ^ u64::from(b)).wrapping_mul(0x100000001b3));
        plugin.dbus_id(format!("ai.nodemode.formanything.d{hash:016x}"))
    };
    plugin.build()
}

#[cfg(target_os = "linux")]
const DESKTOP: desktop_entry::Spec = desktop_entry::Spec {
    id: "ai.nodemode.formanything",
    name: "FormAnything",
    comment: "The Form family's app studio: say what you want, settle it as a brief, and be led with an agent to a working Form app.",
    categories: "Development;IDE;",
};

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_status(app: tauri::AppHandle, state: tauri::State<'_, desktop_entry::DesktopEntry>) -> desktop_entry::Status {
    desktop_entry::status(&app, &state, &DESKTOP)
}

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_set(app: tauri::AppHandle, on: bool) -> Result<desktop_entry::Outcome, String> {
    desktop_entry::set_enabled(&app, &DESKTOP, on)
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_status() -> serde_json::Value {
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_set(on: bool) -> serde_json::Value {
    let _ = on;
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

fn dev_mode() -> bool {
    cfg!(debug_assertions) && std::env::var(SIDECAR_ENV).map(|v| v != "1").unwrap_or(true)
}

pub fn run() {
    reveal::mark_launch();
    if let Some(code) = packaged::command_line() {
        std::process::exit(code);
    }
    #[cfg(target_os = "linux")]
    system_wayland::use_system_wayland();
    let builder = tauri::Builder::default();
    #[cfg(target_os = "linux")]
    let builder = builder.manage(desktop_entry::DesktopEntry::default());
    let app = builder
        .plugin(single_instance())
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .manage(Backend(Mutex::new(None)))
        .manage(Engine(Mutex::new(String::new())))
        .on_window_event(|window, event| {
            if window.label() == "main"
                && matches!(event, WindowEvent::Resized(_) | WindowEvent::Focused(_) | WindowEvent::ThemeChanged(_) | WindowEvent::ScaleFactorChanged { .. })
            {
                traffic_lights::place(window);
            }
        })
        .invoke_handler(tauri::generate_handler![reveal::app_ready, engine_url, traffic_lights::set_window_title, desktop_entry_status, desktop_entry_set, ui_scale::ui_scale_get, ui_scale::ui_scale_set])
        .setup(|app| {
            let handle = app.handle().clone();
            #[cfg(target_os = "linux")]
            desktop_entry::sync(&handle, &DESKTOP);
            reveal::round_splash(&handle);
            if dev_mode() {
                let url = std::env::var(DEV_URL_ENV).unwrap_or_else(|_| DEV_URL.to_string());
                tauri::async_runtime::spawn(async move {
                    if !open_main(&handle, &url, None) {
                        engine_failed(&handle, engine_start::Failure::Window, &engine_start::Tail::default());
                    }
                });
                return Ok(());
            }
            let spawned = match packaged::engine_program() {
                Some(program) => start_engine(&program).map_err(|err| engine_start::Failure::NotStarted(err.to_string())),
                None => Err(engine_start::Failure::Missing),
            };
            tauri::async_runtime::spawn(async move {
                let mut tail = engine_start::Tail::default();
                let found = match spawned {
                    Ok((child, rx)) => {
                        if let Ok(mut slot) = handle.state::<Backend>().0.lock() {
                            *slot = Some(child);
                        }
                        read_port(rx, &mut tail).await
                    }
                    Err(failure) => Err(failure),
                };
                let failure = match found {
                    Ok((port, key)) if open_main(&handle, &format!("http://127.0.0.1:{port}"), key.as_deref()) => return,
                    Ok(_) => engine_start::Failure::Window,
                    Err(failure) => failure,
                };
                engine_failed(&handle, failure, &tail);
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building the FormAnything app");

    app.run(|handle, event| {
        if let RunEvent::Exit = event {
            kill_backend(handle);
        }
    });
}
