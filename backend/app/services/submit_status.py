import json
import shlex
from pathlib import Path

from app.services import licences
from app.services import submit_git as gitfacts
from app.services import submit_rules as rules
from app.services import submit_sources as sources
from app.services.submit import AUTHOR_LOGIN, _shown, item

SHOWN_LIMIT = 3
PRIVATE = ("While {repo} is private, the registry's verify workflow cannot fetch it with its own token, so on the pull request check 2 fails with repository.access and checks 3 to 6 do not run. Check here reads the commit from this folder instead. "
           "Until the repository is public the owners choose how the pull request is checked: on this local report, posted in the pull request with the reviewing owner's own run beside it, or by waiting and running verify again once it is public.")


def cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def _repository(f: dict) -> dict:
    facts = f["facts"]
    if not facts["git"]:
        return item("repository", "missing", "", "git is not on this computer's path, so the repository cannot be read.")
    if not facts["repo"]:
        return item("repository", "missing", "", "The app's folder is not a git repository. Make it one, push it to a public GitHub repository, and come back.")
    if not facts["root"]:
        return item("repository", "missing", "", "The app's folder is inside a larger git repository. The registry reads an app from the root of its own repository.")
    home = f" It is already in {rules.FORK_OWNER}, so no fork is made: this repository is what the family builds, and it may stay private until its release. {PRIVATE.format(repo=rules.fork_of(facts['repository']))}" if rules.in_organisation(facts["repository"]) else " The registry fetches the commit from here, so it must be public by the time the pull request is checked."
    if facts.get("repository_given"):
        if facts.get("given_remote"):
            return item("repository", "ready", facts["repository"], f"Given in the Submit step; the remote {facts['given_remote']} points at it.{home}")
        return item("repository", "warn", facts["repository"], f"Given in the Submit step, but no remote of the app's git points at it, so this computer cannot tell whether the commit is there. In the app's folder run git remote add submit {facts['repository']}.git and push to it.{home}")
    if not facts["remote_url"]:
        return item("repository", "missing", "", "The repository has no remote. Add the public GitHub repository as origin and push.")
    if not facts["repository"]:
        return item("repository", "missing", facts["remote_url"], f"The remote {facts['remote']} is not a GitHub repository; the registry reads public GitHub repositories only.")
    return item("repository", "ready", facts["repository"], f"The remote {facts['remote']}.{home}")


def _commit(f: dict) -> dict:
    head = f["facts"]["head"]
    if not head:
        return item("commit", "missing", "", "There is no commit yet. Commit the app first.")
    branch = f["facts"]["branch"] or "a detached HEAD"
    listed = gitfacts.run(Path(f["root"]), "ls-tree", "-r", "-z", "--name-only", head)
    packed = [n for n in listed.stdout.decode("utf-8", "replace").split("\0") if n.lower().endswith(rules.ARCHIVE_EXT)] if listed.returncode == 0 else []
    if packed:
        return item("commit", "missing", head, f"HEAD on {branch} holds {len(packed)} archive {'file' if len(packed) == 1 else 'files'}: {_shown(packed)}. The registry's check 6 refuses an archive in the tree, since neither the checks nor the review read what it holds: commit the files it holds instead, or remove it, then commit and push.", "project", packed[0])
    return item("commit", "ready", head, f"HEAD on {branch}. The checks, the review and the first build all read this commit and no other.")


def dock_entries(f: dict) -> list[dict]:
    from app.services import agent_programs

    return agent_programs.lent_in(Path(f["root"]))


def _clean(f: dict) -> dict:
    lent = f.get("dock_entries") or []
    own = {e["file"] for e in lent} | {d for e in lent for d in e["folders"]}
    loose = set(f["facts"].get("untracked") or [])
    dirty = [d for d in f["facts"]["dirty"] if d not in own and d not in loose]
    untracked = [d for d in f["facts"]["dirty"] if d not in own and d in loose]
    if not f["facts"]["head"]:
        return item("clean", "missing", "", "There is no commit to compare with.")
    committed = committed_entries(f)
    if committed:
        return item("clean", "missing", f"{len(committed)} with a tab's entry", f"{_shown(committed)} in the commit holds formanything_tab, the dock's temporary entry for a tab, which must never be submitted. Close the tab, remove that entry, commit and push.", "project", committed[0])
    tabs = "; ".join(f"{e['file']} holds the {e['server']} entry of an open {e['program']} tab" for e in lent)
    dock = f" {tabs}: the dock put it there for that tab, it is not counted as your change, and closing the tab puts the file back as it was. Do not commit it: close the tab first, or commit only your own files." if lent else ""
    if dirty:
        return item("clean", "missing", f"{len(dirty)} changed", f"Not committed: {_shown(dirty)}. The submission names a commit, so what is not in it is not submitted. Commit or set aside these changes.{dock}")
    from app.services import submit_git as gitfacts

    tracked = [e["file"] for e in lent if gitfacts.run(Path(f["root"]), "ls-files", "--error-unmatch", "--", e["file"]).returncode == 0]
    if tracked and (f.get("registry") or {}).get("ok"):
        return item("clean", "missing", f"{len(tracked)} lent", f"{_shown(tracked)} is a file of the commit that an open dock tab has changed. The registry's checker reads this folder with --source and refuses a checkout whose tracked files differ from the commit, so close the tab before Check.{dock}")
    if untracked:
        return item("clean", "warn", f"{len(untracked)} untracked", f"No file of the commit is changed, but these are not in git: {_shown(untracked)}. They are not submitted, and the registry's check only notes them; if one belongs to the app, commit it and push, otherwise add it to .gitignore or leave it.{dock}")
    if lent:
        return item("clean", "ready", "clean", f"Nothing of yours is changed.{dock}")
    return item("clean", "ready", "clean", "Nothing is changed or left out of the commit (dist/submission/ aside).")


def committed_entries(f: dict) -> list[str]:
    from app.services import agent_programs, claude_code
    from app.services import submit_git as gitfacts

    root, head = Path(f["root"]), f["facts"]["head"]
    found = []
    for parts in agent_programs.SERVERS_FILES.values():
        rel = "/".join(parts)
        done = gitfacts.run(root, "show", f"{head}:{rel}")
        if done.returncode != 0:
            continue
        try:
            data = json.loads(done.stdout.decode("utf-8", "replace"))
        except ValueError:
            continue
        servers = data.get("mcpServers") if isinstance(data, dict) else None
        if isinstance(servers, dict) and claude_code.TAB_SERVER in servers:
            found.append(rel)
    return found


def _pushed(f: dict) -> dict:
    facts = f["facts"]
    head, branch = facts["head"], facts["branch"]
    repo = facts.get("repository")
    after = f"then Read again. The registry fetches the commit from {repo or 'the public repository'}, so it must be there before the pull request is checked."
    if not head:
        return item("pushed", "missing", "", "There is no commit to push. Commit the app first, then push it.")
    if not facts["remote_url"] and not facts.get("repository_given"):
        url = f"{repo}.git" if repo else "https://github.com/<owner>/<repo>.git"
        return item("pushed", "missing", "not pushed", f"Add a remote and push: in the app's folder run git remote add origin {url}, then git push -u origin {branch or '<branch>'}, {after}")
    if facts["pushed"] is None:
        return item("pushed", "unknown", "", f"Add the repository as a remote and push: in the app's folder run git remote add submit {repo}.git, then git push submit {branch or '<branch>'}, {after} No remote names it now, so whether the commit is there cannot be told.")
    if facts["pushed"]:
        main = f"{facts.get('given_remote') or facts['remote']}/main"
        if rules.in_organisation(repo) and main not in facts["pushed_on"] and gitfacts.text(Path(f["root"]), "rev-parse", "--verify", "--quiet", f"refs/remotes/{main}") is not None:
            return item("pushed", "warn", _shown(facts["pushed_on"]), f"The commit is on {_shown(facts['pushed_on'])} but not on {main}, as far as this computer knows from its last fetch. formcompiler builds an app already in {rules.FORK_OWNER} from its main branch, so the commit to submit is main's: merge the release into main, then git pull in the app's folder and Read again.")
        return item("pushed", "ready", _shown(facts["pushed_on"]), f"The commit is on {_shown(facts['pushed_on'])}, as far as this computer knows from its last fetch.")
    lead, command = push_step(facts)
    return item("pushed", "missing", "not pushed", f"Push it: in the app's folder run {command}, {after} The commit is {head[:7]}. {lead}")


def push_step(facts: dict) -> tuple[str, str]:
    branch = facts["branch"]
    remote = facts.get("given_remote") or facts["remote"]
    upstream = facts.get("upstream") or ""
    if not branch:
        return "HEAD is detached, so there is no branch to push.", f"git switch -c <branch> and git push -u {remote} <branch>"
    if upstream and upstream.partition("/")[0] == remote:
        ahead = facts.get("ahead")
        lead = f"The branch {branch} is {ahead} {'commit' if ahead == 1 else 'commits'} ahead of {upstream}." if ahead else f"{upstream} does not hold it."
        return lead, "git push"
    return f"No branch on {remote} holds it, and {branch} tracks none there.", f"git push -u {remote} {branch}"


def _tag(f: dict) -> dict:
    version = f["conf"].get("version")
    tags = f["facts"]["tags"]
    wanted = {f"v{version}", str(version)} if version else set()
    if wanted & set(tags):
        return item("tag", "ready", next(t for t in tags if t in wanted), "The version's tag points at this commit.")
    if rules.in_organisation(f["facts"].get("repository")):
        return item("tag", "ready", "none needed", f"No tag is needed or wanted: the repository is already in {rules.FORK_OWNER}, and formcompiler's release makes the tag v{version} at the commit it builds. A tag pushed by hand could name another commit than the one released.")
    if tags:
        return item("tag", "warn", _shown(tags), f"Tags at this commit: {_shown(tags)}, none of them v{version}. The registry does not need a tag; a tag makes the reviewed commit easy to find.")
    return item("tag", "warn", "none", f"No tag points at this commit. The registry does not need one; git tag v{version} makes the reviewed commit easy to find.")


def _version(f: dict) -> dict:
    version = f["conf"].get("version")
    if not isinstance(version, str) or not version:
        return item("version", "missing", "", f"{sources.CONF} has no version. Give it the version to submit, x.yy.z, at every version site, then commit and push.", "project", sources.CONF)
    if not rules.VERSION_RE.match(version):
        return item("version", "missing", version, f"Version {version}: {rules.version_advice(version)}. Change it at every version site, then commit and push.", "project", sources.CONF)
    return item("version", "ready", version, f"From {sources.CONF}, a released version by the family rule.", "project", sources.CONF)


def _contract(f: dict) -> dict:
    kept = f["contract"]
    if f["contract_error"]:
        return item("contract", "unknown", "", f"The kit's checker could not run at the commit: {f['contract_error']}", "check")
    if not kept:
        return item("contract", "missing", "", "There is no commit to check.", "check")
    report = kept["report"]
    c = report.get("counts") or {}
    short = kept["commit"][:7]
    if report.get("ok"):
        return item("contract", "ready", f"{c.get('checked', 0)} clauses", f"The Form App Contract holds at {short}: {c.get('checked', 0)} clauses checked, no MUST clause broken, {c.get('should_failed', 0)} SHOULD not held, {c.get('review', 0)} left to the owners' review.", "check")
    first = next((p for p in report.get("problems") or [] if p.get("level") == "MUST"), None)
    where = f" ({first['file']}{':' + str(first['line']) if first.get('line') else ''})" if first and first.get("file") else ""
    lead = f" The first: {first['clause']} {first['message']}{where}." if first else ""
    return item("contract", "missing", f"{c.get('must_failed', 0)} MUST", f"{c.get('must_failed', 0)} MUST clauses are broken at {short}.{lead} Fix them in the app, commit and push.", "check", first.get("file") if first else None, first.get("line") if first else None)


def _entry(f: dict) -> dict:
    rel, entry = f["entry_rel"], f["entry"]
    if entry is None:
        return item("entry", "missing", "", f"{rel} is missing or not JSON: it is the app's proposed entry in formcompiler's registry.", "project", rel)
    catalog = entry.get("catalog") if isinstance(entry.get("catalog"), dict) else {}
    problems = []
    for key in ("id", "name", "kind", "summary", "identifier", "licence"):
        if not catalog.get(key):
            problems.append(f"catalog.{key} is empty")
    if catalog.get("identifier") and f["conf"].get("identifier") and catalog["identifier"] != f["conf"]["identifier"]:
        problems.append(f"catalog.identifier {catalog['identifier']} is not {sources.CONF}'s {f['conf']['identifier']}")
    if catalog.get("kind") and not rules.KIND_RE.match(str(catalog["kind"])):
        problems.append("catalog.kind must be 2 to 24 lower-case letters and hyphens")
    if catalog.get("summary") and len(str(catalog["summary"])) > rules.SUMMARY_MAX:
        problems.append(f"catalog.summary is longer than {rules.SUMMARY_MAX} characters")
    platforms = entry.get("platforms")
    bare = [str(p).rstrip("?").partition("=")[0] for p in platforms] if isinstance(platforms, list) else []
    if not bare or any(p not in rules.PLATFORMS for p in bare):
        problems.append("platforms must list formcompiler's platform names")
    if not isinstance(catalog.get("project_extensions", []), list):
        problems.append("catalog.project_extensions must be a list")
    if problems:
        return item("entry", "missing", rel, f"{rel}: {'; '.join(problems)}. Correct the entry, then commit and push.", "project", rel)
    repo = f["facts"].get("repository")
    built = f"Its repository in formcompiler stays {repo}, already in {rules.FORK_OWNER}." if rules.in_organisation(repo) else "The registry sets its repository to the fork."
    return item("entry", "ready", rel, f"{rel}: {catalog.get('id')}, {catalog.get('kind')}, {catalog.get('identifier')}, {', '.join(bare)}. {built}", "project", rel)


def _products_row(f: dict) -> dict:
    rel = "apps/products-row.json"
    row = f["products_row"]
    if row is None:
        return item("products_row", "missing", "", f"{rel} is missing or not JSON: it is the app's row for FormPortal's catalogue.", "project", rel)
    catalog = (f["entry"] or {}).get("catalog") if isinstance((f["entry"] or {}).get("catalog"), dict) else {}
    differ = [k for k in ("id", "kind", "identifier", "licence") if catalog and row.get(k) != catalog.get(k)]
    if differ:
        return item("products_row", "missing", rel, f"{rel} and {f['entry_rel']} disagree on {', '.join(differ)}; they must agree with the submission. Make the row say what the entry says, then commit and push.", "project", rel)
    return item("products_row", "ready", rel, f"{rel} agrees with {f['entry_rel']} on the id, kind, identifier and licence.", "project", rel)


def _notice(f: dict) -> dict:
    d = f["deps"]
    if not d["notice"]:
        return item("notice", "missing", "", "NOTICE.md is missing; it needs a row for every direct dependency.", "project", "NOTICE.md")
    gaps = [m["name"] for m in d["missing"]]
    if gaps or d["problems"]:
        said = []
        if gaps:
            said.append(f"no NOTICE row for {_shown(gaps)}")
        said += [f"{p['file'] + ': ' if p['file'] else ''}{p['message']}" for p in d["problems"][:SHOWN_LIMIT]]
        first = d["missing"][0] if d["missing"] else None
        return item("notice", "missing", f"{len(gaps)} without a row" if gaps else "lock files", cap("; ".join(said)) + ".", "project", "NOTICE.md" if gaps else (d["problems"][0]["file"] or None), None)
    m = d["manifests"]
    return item("notice", "ready", f"{d['dependencies']} rows", f"Every one of {d['dependencies']} direct dependencies ({m['package.json']} package.json, {m['requirements']} requirements and {m['Cargo.toml']} Cargo.toml files) is named in NOTICE.md, and each manifest has its lock file.", "project", "NOTICE.md")


def _instead_of(f: dict) -> dict:
    alt = f["instead_of"]
    if not alt:
        return item("instead_of", "warn", "", "No instead-of line: neither alt_of in apps/products-row.json (written by the Spec step) nor an \"instead of\" line in spec/SPEC.md, spec/README.md or README.md, so alt_of is left empty, which the registry allows.", "spec", "apps/products-row.json")
    if len(alt["value"]) > rules.ALT_MAX:
        return item("instead_of", "missing", alt["value"], f"The \"instead of\" words are {len(alt['value'])} characters; alt_of takes at most {rules.ALT_MAX}.", "spec", alt["file"], alt["line"])
    if not alt["value"]:
        return item("instead_of", "ready", "nothing", f"alt_of is empty in {alt['file']}: the app stands in for no other product.", "spec", alt["file"], alt["line"])
    return item("instead_of", "ready", alt["value"], f"From {alt['file']} line {alt['line']}: alt_of, the one field of the submission that may name another product.", "spec", alt["file"], alt["line"])


def _clean_room(f: dict) -> dict:
    p = f["provenance"]
    if not p["exists"]:
        return item("clean_room", "missing", "", "spec/PROVENANCE.md is missing. Start the spec; it holds the clean-room statement.", "spec", "spec/PROVENANCE.md")
    if not p["statement"]:
        return item("clean_room", "missing", "", "spec/PROVENANCE.md does not say that no other product's code, binary, help text, artwork or data was opened, copied or used. Say it there in your own words.", "spec", "spec/PROVENANCE.md")
    return item("clean_room", "ready", "stated", f"spec/PROVENANCE.md says: \"{p['statement']}\".", "spec", "spec/PROVENANCE.md")


def _provenance(f: dict) -> dict:
    p = f["provenance"]
    if not p["exists"]:
        return item("provenance", "missing", "", "spec/PROVENANCE.md is missing: it names the public sources the behaviour was specified from.", "spec", "spec/PROVENANCE.md")
    if not p["sources"]:
        return item("provenance", "missing", "0 sources", "spec/PROVENANCE.md lists no [Sn] source. Add each public source you specified the app from.", "spec", "spec/PROVENANCE.md")
    works = " NOTICE.md's third-party section is added as the code the app uses." if f["notice_works"] else " NOTICE.md has no third-party section to add as the code the app uses."
    return item("provenance", "ready" if f["notice_works"] else "warn", f"{p['sources']} sources", f"spec/PROVENANCE.md names {p['sources']} public sources.{works}", "spec", "spec/PROVENANCE.md")


def _licence(f: dict) -> dict:
    catalog = (f["entry"] or {}).get("catalog") if isinstance((f["entry"] or {}).get("catalog"), dict) else {}
    declared = catalog.get("licence")
    info = f["registry"]
    accepted = (info or {}).get("licences") or list(rules.ACCEPTED)
    where = "registry/licences.json" if info and info.get("licences") else "the registry's accepted list"
    lf = f["licence_file"]
    if not lf["file"]:
        return item("licence", "missing", declared or "", "There is no LICENSE at the app's root.", "project", "LICENSE")
    if not declared:
        return item("licence", "missing", "", f"{f['entry_rel']} declares no catalog.licence.", "project", f["entry_rel"])
    text = sources.read(f["root"], lf["file"]) or ""
    if text.lstrip().startswith(rules.LICENCE_PLACEHOLDER):
        return item("licence", "missing", declared, f"{lf['file']} is still the kit's placeholder for {declared}. Replace the whole file with the full text of {declared}, commit and push.", "project", lf["file"])
    row = rules.licence_row(accepted, declared)
    if row is None:
        copyleft = f" {licences.COPYLEFT_NOTE.format(licence=declared)}" if licences.copyleft(declared) else ""
        return item("licence", "warn", declared, f"{declared} is not on {where}. It is not refused: the owners decide on it at review, and may add it there in the same pull request.{copyleft}", "project", f["entry_rel"])
    matches = rules.identify(text, accepted)
    if declared not in matches:
        reads = " or ".join(matches) if matches else "no licence on the list"
        return item("licence", "missing", declared, f"{lf['file']} reads as {reads}, but {f['entry_rel']} declares {declared}. Put the full text of {declared} in {lf['file']}, or declare the licence the file holds, then commit and push.", "project", lf["file"])
    copyleft = " It is copyleft: if approved, the app cannot share code with the Apache-2.0 apps." if row.get("copyleft") else ""
    return item("licence", "ready", declared, f"{lf['file']} reads as {declared}, which is on {where}.{copyleft}", "project", lf["file"])


def _names(f: dict) -> dict:
    sub = f["submission"]
    problems = []
    app_id, name, identifier = sub.get("id"), sub.get("name"), sub.get("identifier")
    if not app_id or not rules.ID_RE.match(str(app_id)):
        problems.append("the id must be 2 to 32 lower-case letters, digits and hyphens, starting with a letter")
    if not name or len(str(name)) > rules.NAME_MAX:
        problems.append(f"the name must be 1 to {rules.NAME_MAX} characters")
    if not identifier or not rules.IDENTIFIER_RE.match(str(identifier)):
        problems.append("the identifier must be reverse-domain, lower case")
    alt = rules.normalise(sub.get("alt_of") or "")
    fork = (rules.fork_of(sub.get("repository") or "") or "").partition("/")[2]
    if len(alt) >= 4:
        for key, value in (("id", app_id), ("name", name), ("identifier", identifier), ("repository", fork)):
            if value and alt in rules.normalise(value):
                problems.append(f"the {key} holds the product named in alt_of")
    taken, read_from = f["taken"]
    for t in taken:
        if app_id and rules.normalise(app_id) in {rules.normalise(i) for i in t["ids"] if i}:
            problems.append(f"the id {app_id} is taken by {t['where']}")
        if name and rules.normalise(name) in {rules.normalise(n) for n in t["names"] if n}:
            problems.append(f"the name {name} is taken by {t['where']}")
        if identifier and t.get("identifier") == identifier:
            problems.append(f"the identifier {identifier} is taken by {t['where']}")
    if problems:
        return item("names", "missing", str(app_id or ""), f"{cap('; '.join(problems[:4]))}. Give the app names of its own in {f['entry_rel']} and {sources.CONF}, then commit and push.", "project", f["entry_rel"])
    if not read_from:
        return item("names", "unknown", str(app_id or ""), "The id, name and identifier follow the rules. Whether they are taken is not known here: there is no formcompiler checkout beside the registry clone and no kept family list. The registry's check 7 answers it.", "project", f["entry_rel"])
    return item("names", "ready", str(app_id or ""), f"The id, name and identifier follow the rules, hold no product named in alt_of and are not taken in {' or '.join(read_from)}.", "project", f["entry_rel"])


def _readme(f: dict) -> dict:
    r = f["readme"]
    if not r["exists"]:
        return item("readme", "missing", "", "README.md is missing. Write one with a ## section that says what the app does and one whose heading names the network, then commit and push.", "project", "README.md")
    if not r["about"]:
        return item("readme", "missing", "", "README.md has no ## section of plain text to say what the app does. Add one, then commit and push.", "project", "README.md")
    if not any(rules_network(d["title"]) for d in r["drawn"]):
        return item("readme", "missing", r["about"]["title"], f"README.md has no ## section whose heading names the network. The submission's README must say what the app sends over the network, or that it sends nothing: add that section, then commit and push.", "project", "README.md")
    titles = [r["about"]["title"]] + [d["title"] for d in r["drawn"]]
    return item("readme", "ready", f"{len(titles)} sections", f"The submission's README takes {_shown(titles)} from README.md.", "project", "README.md", r["about"]["line"])


def rules_network(title: str) -> bool:
    return "network" in title.lower()


def _screenshot(f: dict) -> dict:
    shot = f["screenshot"]
    refused = None if shot else sources.screenshot_refused(Path(f["root"]))
    if refused:
        return item("screenshot", "missing", refused["file"], f"Not taken: {refused['why']}, then commit it. The submission's screenshot is one PNG, JPEG or WebP image of at most 5 MiB whose name matches its bytes.", "project", None)
    if not shot:
        return item("screenshot", "missing", "", "No screenshot: put one image of the app as it is at this commit in docs/ or assets/, named with \"screenshot\" (for example docs/screenshot.png; PNG, JPEG or WebP whose name matches its bytes, at most 5 MiB), and commit it.", "project", None)
    return item("screenshot", "ready", shot, f"{shot} is copied into the submission and shown by its README.", "project", shot)


def _changelog(f: dict) -> dict:
    version = f["conf"].get("version")
    found = f["changelog"]
    if sources.read(f["root"], "CHANGELOG.md") is None:
        return item("changelog", "missing", "", "CHANGELOG.md is missing.", "project", "CHANGELOG.md")
    if not found:
        return item("changelog", "missing", "", f"CHANGELOG.md has no heading for {version} as markdown reads headings (a {version}-rc or a heading inside a code block does not count). Write a line such as ## {version} or ## v{version} and its date above that version's entry, commit and push.", "project", "CHANGELOG.md")
    newest = sources.changelog_newest(Path(f["root"]))
    if newest and newest["version"] != version and newest["line"] < found["line"]:
        return item("changelog", "warn", str(version), f"The newest version in CHANGELOG.md is {newest['version']} (line {newest['line']}), but {sources.CONF} says {version}, so the submission takes the older entry under line {found['line']}. "
                    f"If {newest['version']} is the release, bump every version site to it and commit; if not, the entry above is not submitted.", "project", "CHANGELOG.md", newest["line"])
    return item("changelog", "ready", str(version), f"The entry under CHANGELOG.md line {found['line']} is the submission's changelog.", "project", "CHANGELOG.md", found["line"])


def _credit(f: dict) -> dict:
    c = f["credit"]
    repo = c["repository"]["value"]
    in_org = rules.in_organisation(repo)
    gaps = [k for k in ("author", "contact", "login") if not c[k]["value"]]
    if gaps:
        org = f" {repo} belongs to {rules.FORK_OWNER}, an organisation, which cannot be made a maintainer: give the GitHub login of the person who speaks for the app." if in_org and "login" in gaps else ""
        return item("credit", "missing", "", f"Not known: {', '.join(gaps)}.{org} Give them in the Submit step and save; the credit names them in the fork's README and NOTICE.md and in the family's lists.", None, None)
    problems = rules.origin_problems(repo, c["origin"]["value"])
    if problems:
        return item("credit", "missing", str(c["origin"]["value"]), f"{cap(problems[0])}. Change the original repository in the Submit step.", None, None)
    said = "; ".join(f"{k} {c[k]['value']} ({c[k]['source']})" for k in ("author", "login", "contact"))
    where = f"{repo} is already in {rules.FORK_OWNER}: no fork is made, the repository is its own origin, and {c['login']['value']} is credited as its maintainer." if in_org else f"The fork will be {c['fork']['value']}, crediting {c['origin']['value']}, with {c['login']['value']} made its maintainer."
    if not in_org and str(c["author"]["source"] or "").startswith("NOTICE.md") and str(c["author"]["value"]).strip().casefold() == rules.TEMPLATE_HOLDER.casefold():
        return item("credit", "warn", str(c["author"]["value"]), f"The author is read from NOTICE.md, which still names {rules.TEMPLATE_HOLDER}, the name the family's template is written with, and {repo} is not in {rules.FORK_OWNER}. "
                    f"If you made the app, type the name you want to be credited by under Author and Save credit: the registry credits the author by that name in the fork and in the family's lists. {cap(said)}. {where}")
    if c["login"]["source"] == AUTHOR_LOGIN:
        return item("credit", "warn", str(c["login"]["value"]), f"The login {c['login']['value']} is the author's name on the newest commit that is not a merge, which this computer cannot tell is a GitHub login. If it is the login of the person who will maintain the app, Save credit to keep it; if not, type the right login and save. {cap(said)}. {where}")
    return item("credit", "ready", str(c["author"]["value"]), f"{cap(said)}. {where}")


def _registry(f: dict) -> dict:
    info = f["registry"]
    if not info:
        own = Path(f["root"]) / "dist" / "submission"
        if f.get("registry_found"):
            return item("registry", "warn", "", f"No registry clone chosen, and there is one beside the app at {f['registry_found']}: it is in the Registry clone field, and Use chooses it. Until a clone is chosen, Prepare writes into {own}, and Check runs FormAnything's own checks instead of the registry's.")
        return item("registry", "warn", "", f"No registry clone chosen. Prepare writes into {own}, and Check runs FormAnything's own checks instead of the registry's. To use the registry's own checker, clone it (git clone {rules.REGISTRY_URL}.git) with formcompiler, formadaptor and formportal beside it, then give its folder and Use.")
    if not info["ok"]:
        return item("registry", "missing", info["path"], info["problem"])
    changed = info.get("changed") or []
    if changed:
        clone = shlex.quote(info["path"])
        return item("registry", "missing", info["path"], f"A clone of {rules.REGISTRY}, but {_shown(changed)} {'is' if len(changed) == 1 else 'are'} changed or added in its tools/, kit/, schema/ or registry/, which the registry's own report names as its judgement. "
                    f"A check run with them is not the registry's rules, and its report says so. See them with git -C {clone} status, set them aside, then Prepare and Check again.")
    have = [k for k, v in info["family"].items() if v]
    lack = [k for k, v in info["family"].items() if not v]
    parent = shlex.quote(str(Path(info["path"]).parent))
    beside = f" Beside it: {', '.join(have)}." if have else ""
    if lack:
        loop = f"for r in {' '.join(lack)}; do git clone --depth 1 https://github.com/{rules.FORK_OWNER}/$r.git {parent}/$r; done" if len(lack) > 1 else f"git clone --depth 1 https://github.com/{rules.FORK_OWNER}/{lack[0]}.git {parent}/{lack[0]}"
        what = "the registry's checks 4 and 7 do not run without formcompiler, and a check that does not run does not pass" if "formcompiler" in lack else "the checks read less than verify reads (the agent manifest's schema, the products row's schema and the names taken)"
        beside += f" Not beside it: {', '.join(lack)}, so {what}. Clone them beside the clone, as verify does, then Check again: {loop}"
    if info.get("behind") or info.get("differs"):
        up = info["upstream"]
        if not info.get("behind"):
            on = f" on {info['branch']}" if info.get("branch") else ""
            sub = f["submission"]
            branch = shlex.quote(f"submit/{sub.get('id') or f['row']['id']}-{sub.get('version') or '0.0.0'}")
            clone = shlex.quote(info["path"])
            return item("registry", "warn", info["path"],
                        f"A clone of {rules.REGISTRY}, but its HEAD{on} differs from {up}/main in {_shown(info['differs'])}, so Check and the preview of what approval writes would run other tools than verify and the reviewer's hand-off, which run main's. "
                        f"Start from main first: git -C {clone} fetch {up} && git -C {clone} switch -c {branch} --no-track {up}/main (the branch the pull request commands name), then Prepare and Check again.{beside}")
        clone = shlex.quote(info["path"])
        sub = f["submission"]
        branch = shlex.quote(f"submit/{sub.get('id') or f['row']['id']}-{sub.get('version') or '0.0.0'}")
        on = f" on {info['branch']}" if info.get("branch") else ""
        return item("registry", "warn", info["path"],
                    f"A clone of {rules.REGISTRY}, but its HEAD{on} does not hold {up}/main as this computer last fetched it, so its checker may be older than the one verify runs. "
                    f"Bring it up to date: git -C {clone} fetch {up} && git -C {clone} switch -c {branch} --no-track {up}/main (the branch the pull request commands name), then Prepare and Check again.{beside}")
    fetch = f" The last fetch may be old: git -C {shlex.quote(info['path'])} fetch {info['upstream']} and Read again tells for sure, before Prepare and Check." if info.get("upstream") else ""
    return item("registry", "warn" if lack else "ready", info["path"], f"A clone of {rules.REGISTRY}{', up to date with ' + info['upstream'] + '/main as this computer last fetched it' if info.get('upstream') else ''}.{fetch}{beside}")


def _icon(f: dict) -> dict:
    from app.services import app_icon

    now = app_icon.state(Path(f["root"]))
    if not now["set"]:
        return item("icon", "warn", "", now["said"], "project", None)
    if now["stand_in"]:
        return item("icon", "warn", "stand-in", now["said"], "project", "src-tauri/icons/icon.png")
    return item("icon", "ready", "set", "The app's own icon is set under src-tauri/icons.", "project", "src-tauri/icons/icon.png")


BUILDERS = {
    "repository": _repository, "commit": _commit, "clean": _clean, "pushed": _pushed, "tag": _tag, "version": _version,
    "contract": _contract, "entry": _entry, "products_row": _products_row, "notice": _notice, "instead_of": _instead_of,
    "clean_room": _clean_room, "provenance": _provenance, "licence": _licence, "names": _names, "readme": _readme,
    "screenshot": _screenshot, "icon": _icon, "changelog": _changelog, "credit": _credit, "registry": _registry,
}


def items(found: dict) -> list[dict]:
    from app.services.submit import ITEMS

    return [BUILDERS[key](found) for key in ITEMS]
