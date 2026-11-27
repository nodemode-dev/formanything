from app.features.source import P_APP
from app.operations import Op, Param, register
from app.services import skills

register(
    "skills",
    Op("skills_list", "App skills", "The skill packs in a pulled family app's source: each pack's name, description, file count and sub-skills, and the skill names its release lists. Pull the source first with source_get.", skills.listing, [P_APP], route=("GET", "/api/skills/{app}"), cli=("skills", "list")),
    Op("skills_read", "Read skill", "Read one file of a skill pack in a pulled family app's source: its SKILL.md by default, or a sub-skill or reference such as sub-skills/agent-dock/SUB-SKILL.md.", skills.read, [
        P_APP,
        Param("pack", help="The pack's folder or name, such as formcad-driving.", required=True, positional=True),
        Param("path", help="A file inside the pack (default SKILL.md).", positional=True),
    ], route=("GET", "/api/skills/{app}/{pack}"), cli=("skills", "read")),
)
