---
name: android-providers-menus
description: "FormAnything 0.15.0 on Android, its language model providers and Assistant, and its menus and titlebar. Use when the person runs FormAnything on an Android tablet, phone, DeX or Chromebook and asks what works there, wants an agent through Termux, chooses or sets up a provider (OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio or their own), turns the Assistant on, or asks where the menus are on Linux, Windows or macOS and how to get the desktop's own titlebar back on Linux."
---

# android-providers-menus

## Purpose

Answer where FormAnything runs, what each place can do, and how the person reaches it, without guessing. Hands back which surface is in use (desktop or Android, which form factor), what the person must set once, and anything that is not available there.

## Preconditions

None. The facts here are the app's; read `references/tools.md` for the tools themselves.

## Android

- One APK, `formanything-[version]-android-arm64.apk`, for Android 14 (API 34) and newer on 64-bit Arm. The engine is the desktop's own, run inside the app; the window is the same window.
- Form factors: `desktop` (a window at least 1024 dp wide with a mouse or touchpad) keeps the desktop layout; `tablet` (at least 600 dp) has touch-sized controls; `phone` is one column. The menu row shows on every form factor, with or without a keyboard, and scrolls sideways when the window is too narrow for it; the top bar's last button also opens every command.
- Works as on a computer: Ideas and the brief, New, the project's files, Spec, Check and the kit's fixes, Docs, Preferences, the Assistant. Sharing text to FormAnything starts a new idea with it.
- Not on Android, each saying so in one sentence: Build's steps, Submit's git steps, pulling a family app's source, terminal tabs, Chat and the MCP server for outside agents. Do those on a computer.
- Apps are kept in the app's private storage. File, Save a Copy puts the open one into a folder the person chooses with Android's sheet, for a computer to build and submit. New asks for no folder there, and Open Folder is not in the menu.
- Settings survive a restart. A start that fails shows its reason and Try again. Versions before 0.15.0 showed only `{"detail": "Not Found"}`: update. 0.15.0 was not run on a device by its developers; say so when asked.
- Agents: the dock's Termux agents tab lists Claude Code, Codex, OpenCode and Grok Build only when Termux reports them installed, each started in a Termux session. Termux needs two things once: the app allowed to run commands in Termux, and `allow-external-apps=true` in `~/.termux/termux.properties`. Cursor and Antigravity never appear on Android. Ollama is reached by its address as a provider.

## Providers and the Assistant

- Preferences, Providers holds the provider: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, and any number of the person's own OpenAI-compatible providers (name, address, key, model). List models fills the model from the provider's own list.
- Keys are kept in the computer's password store, or in a sealed file where there is none (on Android, sealed under the Android Keystore), and are sent only to that provider's address. Never ask the person to paste a key into a chat or a file.
- The Assistant (a tab of the agent dock, and View, Assistant) is off until the person turns it on there. It runs only the window's own commands, the ones the menus and keys run; anything that asks for approval still asks.

## Menus and titlebar

- Linux and Windows: FormAnything draws its own titlebar: the mark, the menus (File, Edit, View, Project, Build, Window, Help), the centred project name, the tools, then minimise, maximise or restore and close. Drag on empty bar space, double-click to maximise, resize from any edge.
- Linux: Preferences, Look, "Use the desktop's titlebar" brings the desktop's own titlebar back, with the menus in the row under it; it switches at once.
- macOS: the menus are only in the menu bar at the top of the screen, never in the window.

## Gate

You named the surface and form factor, said plainly what is not available there, and never asked for a key in chat.

## Hands back

The surface, what the person set or must set, and the next step.
