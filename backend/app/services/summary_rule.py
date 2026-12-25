import re

from app.services.errors import OpError

MAX = 160
DASHES = re.compile("[\u2013\u2014]")
PICTOGRAPHS = re.compile("[\U0001f000-\U0001ffff\u2600-\u27bf\u2b00-\u2bff\ufe0f]")


def check(value: str, code: str = "bad_request") -> str:
    said = ""
    if len(value) > MAX:
        said = f"is at most {MAX} characters, since New, the registry and the family's list take no more: shorten it"
    elif DASHES.search(value):
        said = "holds a long dash, which the contract keeps out of every file: use a comma, a colon or a new sentence"
    elif PICTOGRAPHS.search(value):
        said = "holds an emoji or a pictograph, which the contract keeps out of every file: say it in words"
    elif not value.isprintable():
        said = "holds a sign that does not print, such as a no-break space or a line break: type it as plain text on one line"
    if said:
        raise OpError(code, f"The summary {said}.", "summary")
    return value
