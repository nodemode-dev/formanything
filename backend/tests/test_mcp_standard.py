"""FormAnything engine: window authority and MCP contract checks.

Run from backend/: python -m pytest -q tests
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

os.environ["FORMANYTHING_HOME"] = tempfile.mkdtemp(prefix="fa-test-")
os.environ.pop("FORMANYTHING_WINDOW_KEY_STDOUT", None)
CLAIM = "launcher-secret-" + "a" * 32
os.environ["FORMANYTHING_WINDOW_CLAIM"] = CLAIM
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app import main, mcp, operations  # noqa: E402
from app.services import agent_token, consent, window_key  # noqa: E402

BASE = "http://127.0.0.1:8269"


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app, base_url=BASE) as c:
        yield c


def rpc(client, method, params=None):
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
    return client.post("/mcp", headers={"authorization": "Bearer " + agent_token.token(), "content-type": "application/json"}, content=json.dumps(body))


@pytest.mark.parametrize("headers", [{}, {"x-formanything-claim": "wrong-" + "x" * 20}])
def test_window_key_is_never_given_without_the_launcher_secret(client, headers):
    window_key.STATE["claimed"] = False
    res = client.post("/api/window/key", headers=headers)
    assert res.status_code in (401, 403, 404), res.text
    assert window_key.KEY not in res.text


def test_agent_token_cannot_claim_the_window_key(client):
    window_key.STATE["claimed"] = False
    res = client.post("/api/window/key", headers={"x-formanything-claim": CLAIM, "authorization": "Bearer " + agent_token.token()})
    assert res.status_code in (401, 403, 404), res.text
    assert window_key.KEY not in res.text


def test_window_key_is_given_once_even_when_no_window_is_left(client):
    window_key.STATE["claimed"] = False
    first = client.post("/api/window/key", headers={"x-formanything-claim": CLAIM})
    assert first.status_code == 200
    window_key.STATE["live"] = 0
    window_key.STATE["seen"] = 0.0
    assert client.post("/api/window/key", headers={"x-formanything-claim": CLAIM}).status_code == 409


@pytest.mark.parametrize("path", ["/api/consent/pending", "/api/mcp/calls"])
def test_window_only_reads_need_the_window_key(client, path):
    assert client.get(path).status_code == 403
    assert client.get(path, headers={"x-agent": "x", "authorization": "Bearer " + agent_token.token()}).status_code == 403
    assert client.get(path, headers={window_key.HEADER: window_key.KEY}).status_code == 200


def test_agent_token_cannot_answer_a_question(client):
    res = client.post("/api/consent/answer", headers={"authorization": "Bearer " + agent_token.token()}, json={"id": "x", "answer": "allow"})
    assert res.status_code == 403


def test_question_waits_90_seconds():
    assert consent.WAIT == 90.0


def test_hints_helper_refuses_bad_declarations():
    with pytest.raises((TypeError, ValueError)):
        mcp.hints(title="x", read_only=True, destructive=True, idempotent=True, open_world=False)
    with pytest.raises((TypeError, ValueError)):
        mcp.hints(title="x", read_only=None, destructive=False, idempotent=True, open_world=False)


def test_register_refuses_a_change_marked_read_only():
    op = operations.Op("probe_bad", "Probe", "x", lambda: None, destructive=True)
    with pytest.raises(ValueError):
        operations.register("probe", op)


def test_every_tool_has_title_and_four_boolean_hints():
    for tool in mcp.tools():
        ann = tool["annotations"]
        assert ann["title"] == tool["title"]
        for hint in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
            assert isinstance(ann[hint], bool)
        assert not (ann["readOnlyHint"] and ann["destructiveHint"])


@pytest.mark.parametrize("name", ["source_remove", "projects_forget"])
def test_removals_ask_and_are_destructive(name):
    op = operations.find(name)
    assert op.approval and op.destructive


def test_check_folder_asks_outside_listed_projects():
    op = operations.find("check_folder")
    assert op.approval and op.asks is not None and op.asks(folder=tempfile.gettempdir())


def test_unknown_argument_is_a_tool_error_naming_what_it_takes(client):
    res = rpc(client, "tools/call", {"name": "formanything_projects_list", "arguments": {"nope": 1}})
    result = res.json()["result"]
    assert result["isError"] is True
    assert "takes" in result["content"][0]["text"]


def test_arguments_that_cannot_be_shown_in_full_are_refused():
    from app.services.errors import OpError

    with pytest.raises(OpError):
        consent._shown("x" * 5000)
    assert consent._shown({"a": "y" * 300}) == json.dumps({"a": "y" * 300})


def test_hidden_and_blank_characters_are_shown_as_escapes():
    shown = consent._shown("report‮fdp.exe​ㅤ")
    assert shown == "report\\u202efdp.exe\\u200b\\u3164"
