# Submitting

Submit prepares your app's submission to formanything-registry, checks it and prints the commands that open the pull request. It never pushes, signs, runs `gh` or opens the pull request; you do, with your own git. Nothing in the Submit pane sends anything over the network.

The checklist has an **App icon** item. It is a Note and never blocks: it says when the icon is missing or is still FormAnything's plain square stand-in, and where to set your own image (Project, the Icon card).

## Before you open Submit

The app's folder must be a git repository with a remote on GitHub and a commit, because the registry fetches that commit from the remote and checks it there. The new app from New is not one yet:

```sh
cd ~/apps/tidechart
git init -b main
git remote add origin https://github.com/<you>/tidechart.git
git add -A && git commit -m "feat: first version"
```

The checklist then reads the repository, the commit and a clean tree as ready. Two things the template does not give you are a screenshot (one image named with "screenshot" in `docs/` or `assets/`, which the pane wants as PNG, JPEG or WebP of at most 5 MiB, whose first bytes are the type its name says: a GIF saved as `screenshot.png` is named as such and not taken) and the clean-room papers from the Spec step. The commit may hold no archive file such as a `.zip`: the pane names it and the registry's check 6 refuses it. Prepare is refused while the README or another file it reads has uncommitted changes, and the pane names the file; commit and push, or set the change aside.

## What a run showed

A made app with a local repository and one commit, a screenshot, and a Spec step started and committed, gave these in the pane:

- The checklist of twenty items, with "Commit pushed" missing until the push is made (here it never was: the remote was a stand-in address) and the clean-room statement and provenance missing until the spec was started and committed; the detail line of each says what fixes it, for example "Push it: in the app's folder run git push -u origin main, then Read again."
- **Prepare** wrote five files (submission.json, `README.md`, `PROVENANCE.md`, `CHANGELOG.md` and the screenshot) into the app's own `dist/submission/<id>/`, because no registry clone was chosen. The card said "5 files, just now, at" the commit's short hash and "Left out: Nothing: every part had a source."
- **Check** with no clone ran FormAnything's own checks: Shape, Repository, the Form App Contract and Dependencies passed, and the proposed registry entry, Refusals, Names and Block list said "Not run" with the reason. A check that did not run does not pass, so choose a clone of the registry to run all eight.
- The files card showed the four files and a fifth tab, **Pull request text**: the registry's template filled in from the prepared files.
- **Pull request** printed nine commands in order: the app's own push, clone your fork of the registry, go into it, copy the prepared folder in, `git switch -c submit/<id>-<version>`, `git add` of only the submission's folder, `git commit`, `git push -u origin` of that branch, and the address that opens the pull request with the text filled in. With `gh` on the computer, steps that have a `gh` form show it too.

## The registry clone

Choose a local clone of formanything-registry with **Use** to have Prepare write `submissions/<id>/` in it and Check run the registry's own checker, which is the whole set of eight. A clone beside the app's folder is offered in the field. If the clone cannot run the checks (a formcompiler, formadaptor or FormPortal checkout beside it is missing, or its HEAD lacks the registry's main), the pane says which and gives the commands.

## A private repository

The registry's check 2 fetches the app from GitHub with its own token, which cannot read a private repository, so on the pull request check 2 fails with `repository.access` and checks 3 to 6 are not run. Submit's own check reads your local checkout and passes. Whether the owners then approve on the local report, with the reviewer's own run beside it, or wait until the repository is public and run the registry's check again is theirs to choose and is not decided: the repository item and the check's notes give both paths. They were read from the engine; no private repository was available to run them against.

## Credit

Author, contact, the GitHub login of a person, the submitted repository and the original repository to credit. FormAnything offers each from the app's files and says where it found it ("From NOTICE.md line 4", "From the repository's owner"); **Save credit** writes only what you typed or confirmed. The login must be a person's, never `nodemode-dev`. An app whose repository is already in nodemode-dev is not forked.

## The whole day

`docs/FIRST_SUBMISSION.md` is a runbook for the owners' first submission, screen by screen and command by command, with what each owner does and what to do when a check fails. `docs/SUBMITTING.md` walks through a submission in general, with the example app FormDemo.

Windows: the commands are bash; run them in Git Bash. Not run on Windows or macOS here. On Android, Submit's git steps say they need a computer.

The full reference is "Submit" in `docs/MANUAL.md`, with `docs/SUBMITTING.md` and the worked example `docs/FIRST_SUBMISSION.md`.
