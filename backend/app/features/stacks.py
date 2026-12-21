from app.operations import Op, Param, register
from app.services import stacks

register(
    "stacks",
    Op("stacks_list", "Starter kits", "The starter kits projects_new can make an app from, and the default: each with its id, name, one-line summary, "
       "what it is good for and not for, its languages and the toolchains it needs. Every kit has the same window, menus, dock and desktop shell; only the engine differs.",
       stacks.listing, route=("GET", "/api/stacks")),
    Op("stacks_suggest", "Suggest a starter kit", "The starter kit that suits an app, from what the person wrote about it: {id, why}, why being one sentence that names the words it went by. "
       "It matches plain words and runs no model. The person chooses; tell them the reason and that another kit can be taken.", stacks.suggest, [
        Param("text", help="What the app is meant to do, in the person's own words.", positional=True),
        Param("kind", help="The app's kind, one word, such as viewer or audio."),
    ], route=("POST", "/api/stacks/suggest")),
)
