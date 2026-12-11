from config.settings import settings
from common import read_json, write_json

def set_approval(idea_id, decision):
    p = settings.output / "ideas" / f"{idea_id}.json"
    if not p.exists():
        raise FileNotFoundError(f"No idea found: {idea_id}")
    idea = read_json(p)
    if not idea.get("reference_image"):
        raise RuntimeError("Generate a reference image before approving.")
    idea["approval"] = decision
    idea["status"] = "approved" if decision == "approved" else "rejected"
    write_json(p, idea)
    return idea
