# Preferences

Open Preferences from the foot of the sidebar, the button at the right of the title bar, File, Preferences, or Ctrl+, (Cmd+, on a Mac). It opens over the page you are on as two panels: a tab per section at the left, every section as a card at the right. Each change is saved at once; there is no Save button except where a value is checked first. **Done**, Escape or a click outside closes it. The section "Preferences" of `docs/MANUAL.md` has every row.

| Section | What is in it |
| --- | --- |
| Appearance | **Theme** (26 themes, FORM-DARK first), **Accent** (the Form spectrum or a colour you pick), **Interface size** (75 % to 150 %, or your own from 50 % to 200 %), **Applications menu** (Linux AppImage only), **Agent dock** (At the bottom or At the right), and on Linux **Use the desktop's titlebar** |
| New apps | **Default licence**: one of the eight licences the registry accepts, or any other SPDX id. New opens on it, and an agent that makes an app without naming a licence gets it |
| Data folder | where FormAnything keeps its settings, projects list, pulled sources, check reports, build logs and submissions, with **Copy path**, the size, the largest parts and **Measure again**. A project itself stays in its own folder |
| Where tools are | a box for Node and one for Python (the folder or the program), what was found for each, and the folders looked in. **Save** refuses a path that is not there, a file that will not run, Node older than 22.12 or Python older than 3.12. Only you change it here; an agent or the command line is refused |
| Providers | the language model for the Assistant: **Turn the assistant on**, **Provider** (OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, your own providers, or your own OpenAI-compatible provider), the model (**List models** fills it from the provider), and **Save key** |
| Registry clone | the clone of formanything-registry that Submit uses for the open project, with **Choose in Submit** |
| Keys | every key the window answers, from the same list as the command palette |
| Trusted agents | each agent program you answered **Always allow in this project** for, with the project, when, and **Take back** |

## Keys for providers

A provider's key is kept in FormAnything's data folder, readable only by your account, and sent only to that provider. The box never shows it again: only that one is saved and its last four characters. The address of a hosted provider is fixed; Ollama's and LM Studio's can be any address on your network.

## On Android

Preferences works the same on Android. Where tools are has nothing to find there, because Build does not run on Android. See [[Manual-Android]].

Related: [[Manual-Agent-Dock]] · [[User-Manual]]
