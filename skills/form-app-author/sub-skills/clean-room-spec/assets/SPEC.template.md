# [Name] 0.x · functional specification

Version 0.1.0 · written [date] · clean room, from the public sources in `PROVENANCE.md`

This file says what a person can do with [Name] and what they see. It describes outcomes, not code. Each rule ends with the id of the public source it was learned from, such as `[S1]`, or with `[our own design]`. The names [Name] gives its own features are in `NAMES.md`.

## 0. Ground rules

### 0.1 What a document is

- [What the person's work is made of, in the app's own words: the things in it, how they relate, what is saved.] [S1; our own design]

### 0.2 Units and conventions

- [Units, axes, formats a number is shown in, and anything every later section relies on.] [S1]

### 0.3 One command catalogue

- Every action in this specification is a command in one catalogue owned by the engine. The window's menus, buttons, keys and gestures, the command line `./[id] cli`, and the MCP tools all call the same commands with the same arguments. [our own design]
- A command has an id written `area.verb`, named arguments and a result. The command line runs it as `./[id] cli run area.verb name=value`; the MCP tool is `cmd_area_verb`. [our own design]
- Each command either only reads or is one undo step, however much it changes. A change from an outside agent waits for the person's approval in the window. [our own design]
- The window never changes the document by itself; it sends a command and draws what the engine reports. [our own design]

### 0.4 While the engine works

- [What the person sees during a long command: progress, what stays usable, how to cancel.] [our own design]

## 1. [First feature area]

### 1.1 What the person sees

- [Each visible part, where it is, what it shows when empty and when full.] [S2]

### 1.2 Rules

- [Each behaviour as an outcome the person can observe.] [S2; our own design]

### 1.3 Edge cases

- [Empty input, the largest input, a refused action and the sentence the person reads.] [our own design]

### 1.4 Commands

| Command | Reached from | Reads only |
| --- | --- | --- |
| `[area].[verb]` | [menu item, button, key] | [yes or no] |

## 2. [Next feature area]

[Repeat the four parts for every area.]

## Later

- [What is deliberately not in 0.x, and why.] [our own design]
