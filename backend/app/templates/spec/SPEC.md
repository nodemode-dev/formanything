# {{name}} · functional specification

Version {{version}} · written {{date}} · clean room, from the public sources in `PROVENANCE.md`

This file says what a person can do with {{name}} and what they see. It describes outcomes, not code. Each rule ends with the id of the public source it was learned from, such as `[S1]`, or with `[our own design]`. Another product is never named here; `PROVENANCE.md` is the one file that names where a public page came from.

## 0. Ground rules

### 0.1 What the app works on

- (The thing a person makes or changes with {{name}}, in one or two sentences.) [our own design]

### 0.2 One command catalogue

- Every action in this specification is a command in one catalogue owned by the engine. The window's menus, buttons and keys, the command line `./{{id}} cli` and the MCP tools all call the same commands with the same arguments. [our own design]
- A command that changes the person's work from an outside agent waits for the person's approval in the window. [our own design]

## 1. First use

- (What the person sees on first start, and what happens before the first piece of work is made.) [our own design]

## 2. (The first area of work)

- (One outcome per line: what the person does, what they see, what is kept.) [S1]

## Open questions

- (Anything the sources did not settle, with what would settle it.)
