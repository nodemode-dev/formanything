from app import operations
from app.operations import Op, register


def _param(p) -> dict:
    return {"name": p.name, "type": p.type, "help": p.help, "required": p.required, "enum": p.enum, "default": p.default, "minimum": p.minimum, "maximum": p.maximum}


def listing() -> dict:
    rows = []
    for op in operations.table():
        rows.append({
            "name": op.name,
            "feature": op.feature,
            "title": op.title,
            "summary": op.summary,
            "read_only": op.read_only,
            "approval": op.approval,
            "open_world": op.open_world,
            "route": {"method": op.route[0], "path": op.route[1]} if op.route else None,
            "cli": " ".join(op.words()) or None,
            "tool": f"formanything_{op.name}" if op.mcp else None,
            "params": [_param(p) for p in op.params],
        })
    return {"count": len(rows), "feature_errors": operations.load(), "operations": rows}


register(
    "catalogue",
    Op("operations", "Operations", "Every operation of the engine from its one table: name, feature, title, summary, whether it only reads, needs the person's approval or reaches the network, and its route, command line words, MCP tool and parameters.", listing, route=("GET", "/api/operations"), cli=("operations",), mcp=False),
)
