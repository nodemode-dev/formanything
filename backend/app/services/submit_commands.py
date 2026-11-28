import shlex
import shutil
from pathlib import Path
from urllib.parse import urlencode

from app.services import submit, submit_body
from app.services import submit_rules as rules

URL_MAX = 7000

NOTE = "FormAnything never pushes, never signs and never opens the pull request for you. These are the commands for you to run yourself, in a terminal, in this order; read each before you run it."
UPSTREAM_REPO = "formanything-registry"


def _q(text: str) -> str:
    return shlex.quote(str(text))


def _remote_for(info: dict, owner: str) -> str | None:
    for r in info.get("remotes") or []:
        parsed = rules.parse_repository(r.get("repository") or "")
        if parsed and parsed[0].lower() == owner.lower() and parsed[1].lower() == UPSTREAM_REPO:
            return r["name"]
    return None


def commands(pid: str) -> dict:
    found = submit.gather(pid)
    sub = found["submission"]
    app_id = sub.get("id") or pid
    version = sub.get("version") or "0.0.0"
    name = sub.get("name") or app_id
    login = found["credit"]["login"]["value"]
    info = found["registry"] if found["registry"] and found["registry"]["ok"] else None
    branch = f"submit/{app_id}-{version}"
    gh = shutil.which("gh") is not None
    steps: list[dict] = []
    add = lambda key, command, note="", gh_form="": steps.append({"key": key, "command": command, "note": note, "gh": gh_form if gh else ""})
    own = rules.in_organisation(found["facts"].get("repository")) or bool(login and login.lower() == rules.FORK_OWNER)
    fork_owner = rules.FORK_OWNER if own else (login or "<your-login>")
    facts = found["facts"]
    if facts.get("head") and facts.get("branch") and facts.get("remote") and facts.get("pushed") is False:
        from app.services.submit_status import push_step

        lead, push = push_step(facts)
        add("app", f"cd {_q(str(found['root']))} && {push}", f"First the app's own commit, which the registry fetches from {facts.get('repository')}. {lead}")
    if info:
        clone = info["path"]
        upstream = _remote_for(info, rules.FORK_OWNER)
        fork = upstream if own else _remote_for(info, fork_owner)
        add("enter", f"cd {_q(clone)}", "The registry clone the submission was prepared in.")
        if not fork and own:
            fork = upstream = "registry"
            add("fork", f"git remote add registry {rules.REGISTRY_URL}.git", f"The registry itself: an app already in {rules.FORK_OWNER} is proposed from a branch of {rules.REGISTRY}, with no fork of it.")
        elif not fork:
            fork = "fork"
            add("fork", f"git remote add fork https://github.com/{fork_owner}/{UPSTREAM_REPO}.git", f"Your fork of {rules.REGISTRY}, made on GitHub first if you have none.", f"gh repo fork {rules.REGISTRY} --remote=false")
        base = f"{upstream}/main" if upstream else ""
        if info.get("branch") != branch:
            if upstream:
                add("fetch", f"git fetch {_q(upstream)} main", f"The registry's main branch as it is now.")
            add("branch", f"git switch -c {_q(branch)}{' --no-track ' + _q(base) if base else ''}", f"A branch for this one submission, started from {base or 'the clone as it is'}; --no-track keeps git from setting it to follow {base or 'another branch'}, so its upstream is set by the push below.")
    else:
        folder = str(submit.target(found))
        if own:
            add("fork", f"git clone {rules.REGISTRY_URL}.git", f"The registry itself: an app already in {rules.FORK_OWNER} is proposed from a branch of {rules.REGISTRY}, with no fork of it.")
        else:
            add("fork", f"git clone https://github.com/{fork_owner}/{UPSTREAM_REPO}.git", f"Your fork of {rules.REGISTRY}, made on GitHub first.", f"gh repo fork {rules.REGISTRY} --clone")
        add("enter", f"cd {UPSTREAM_REPO}")
        add("copy", f"mkdir -p submissions/{_q(app_id)} && cp -R {_q(folder + '/.')} submissions/{_q(app_id)}/", "The prepared folder, into the clone. These are bash commands; on Windows run them in Git Bash, which the family's launchers use too.")
        add("branch", f"git switch -c {_q(branch)}", "A branch for this one submission.")
        fork = "origin"
    add("add", f"git add -- submissions/{_q(app_id)}", "Only the submission's folder.")
    add("commit", f"git commit -m {_q(f'feat(submissions): propose {app_id} {version}')} -- submissions/{_q(app_id)}", "Your commit, made and signed (or not) by your own git.")
    add("push", f"git push -u {_q(fork)} {_q(branch)}", f"To a branch of {rules.REGISTRY} itself; the pull request is opened from there." if own else "To your fork; the pull request is opened from there.")
    head = branch if own else f"{fork_owner}:{branch}"
    compare = f"{rules.REGISTRY_URL}/compare/main...{head if own else f'{fork_owner}:{UPSTREAM_REPO}:{branch}'}?expand=1"
    title = f"Submit {name} {version}"
    body = submit_body.read(pid)
    filled = f"{compare}&{urlencode({'title': title, 'body': body})}" if body else ""
    if body and len(filled) <= URL_MAX:
        add("pull", filled,
            "Open this address to start the pull request with its title and the text Submit filled in from the prepared files and the last check (the Pull request text tab above shows it). "
            "Read it, add why you chose the licence, tick the two boxes that are yours to tick, then create it.",
            f"gh pr create --repo {rules.REGISTRY} --base main --head {_q(head)} --title {_q(title)} --body-file {_q(str(submit_body.path(pid)))} --web")
    elif body:
        add("pull", compare,
            "Open this address to start the pull request, and replace the template with the text in the Pull request text tab above, which is too long to carry in the address. "
            "Add why you chose the licence and tick the two boxes that are yours to tick.",
            f"gh pr create --repo {rules.REGISTRY} --base main --head {_q(head)} --title {_q(title)} --body-file {_q(str(submit_body.path(pid)))} --web")
    else:
        add("pull", compare, "Open this address to start the pull request; fill in the template: what the app does, what it sends over the network, and its licence. Prepare fills it in for you.", f"gh pr create --repo {rules.REGISTRY} --base main --head {_q(head)} --title {_q(title)} --web")
    report = submit_body.report_path(pid)
    if body and report.is_file():
        add("report", f"cat {_q(str(report))}", "The registry's whole report from the last check, with this computer's folders left out. Once the pull request is open, post it as a comment: "
            "while the app's repository is private it is what the owners approve on if they choose the local report, and the record of this check if they wait for verify.", f"gh pr comment {_q(head)} --repo {rules.REGISTRY} --body-file {_q(str(report))}")
    return {"id": pid, "branch": branch, "gh": gh, "login": login, "registry": info["path"] if info else None, "commands": steps, "note": NOTE, "title": title}
