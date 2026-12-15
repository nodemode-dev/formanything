from fastapi.responses import JSONResponse

STATUS = {
    "bad_request": 400,
    "invalid_name": 400,
    "invalid_id": 400,
    "invalid_folder": 400,
    "invalid_identifier": 400,
    "invalid_kind": 400,
    "invalid_summary": 400,
    "invalid_licence": 400,
    "invalid_port": 400,
    "invalid_path": 400,
    "outside_project": 400,
    "symbolic_link": 400,
    "not_text": 415,
    "not_a_project": 422,
    "window_key": 403,
    "agent_token": 401,
    "declined": 403,
    "no_window": 409,
    "unanswered": 408,
    "origin": 403,
    "not_found": 404,
    "folder_missing": 404,
    "id_taken": 409,
    "folder_exists": 409,
    "path_taken": 409,
    "kit_missing": 503,
    "python_missing": 503,
    "family_unreachable": 503,
    "git_missing": 503,
    "not_on_android": 409,
    "no_source": 404,
    "no_release": 404,
    "source_busy": 409,
    "no_spec": 409,
    "build_busy": 409,
    "port_busy": 409,
    "no_launcher": 422,
    "not_offered": 422,
    "cannot_run_here": 422,
    "source_failed": 502,
    "tool_failed": 502,
    "tool_timeout": 504,
    "failed": 500,
}


class OpError(Exception):
    def __init__(self, code: str, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.code = code if code in STATUS else "bad_request"
        self.message = message
        self.field = field

    @property
    def status(self) -> int:
        return STATUS[self.code]

    def body(self) -> dict:
        return {"error": {"code": self.code, "message": self.message, "field": self.field}}


def answer(err: OpError) -> JSONResponse:
    return JSONResponse(err.body(), status_code=err.status)
