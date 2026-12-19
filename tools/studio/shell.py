"""Routes every panel shares: the local projects and their patterns."""
from . import arrange, build, card, jobsview, library, make, pattern

PANELS = (card, pattern, arrange, build, library, make, jobsview)


def register(studio, ctx, start=""):
    """Add the shared routes and every panel's. start: the project id the page opens with."""
    def projects(s, r):
        return 200, {"projects": ctx.projects(), "start": start}

    def patterns(s, r):
        try:
            return 200, ctx.patterns((r.query.get("project") or [""])[0])
        except ValueError as e:
            return 422, {"problems": [str(e)]}

    studio.route("GET", "/api/projects", projects)
    studio.route("GET", "/api/patterns", patterns)
    for panel in PANELS:
        panel.register(studio, ctx)
