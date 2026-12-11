import json, logging, sqlite3, time
from datetime import date
from pathlib import Path
from config.settings import settings

def setup_logging():
    settings.logs.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=getattr(logging, __import__("os").getenv("LOG_LEVEL", "INFO").upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(settings.logs / "pipeline.log", encoding="utf-8")],
        force=True,
    )

def logger(name):
    return logging.getLogger(name)

def connect_db():
    c = sqlite3.connect(settings.db)
    c.execute("CREATE TABLE IF NOT EXISTS spend (day TEXT, kind TEXT, item_id TEXT UNIQUE, usd REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS counters (day TEXT, kind TEXT, item_id TEXT UNIQUE)")
    c.commit()
    return c

def today():
    return date.today().isoformat()

def count_today(kind):
    with connect_db() as c:
        return c.execute("SELECT COUNT(*) FROM counters WHERE day=? AND kind=?", (today(), kind)).fetchone()[0]

def record(kind, item_id):
    with connect_db() as c:
        c.execute("INSERT OR IGNORE INTO counters VALUES(?,?,?)", (today(), kind, item_id))

def spend_today():
    with connect_db() as c:
        return float(c.execute("SELECT COALESCE(SUM(usd),0) FROM spend WHERE day=?", (today(),)).fetchone()[0])

def reserve_spend(kind, item_id, estimate_text):
    if not estimate_text:
        if not settings.allow_unpriced:
            raise RuntimeError(f"Set ESTIMATED_{kind.upper()}_COST_USD in .env from current Google pricing, or consciously enable ALLOW_UNPRICED_GENERATION.")
        estimate = 0.0
    else:
        estimate = float(estimate_text)
        if estimate < 0:
            raise ValueError("Cost estimate must not be negative.")
    projected = spend_today() + estimate
    if projected > settings.daily_budget:
        raise RuntimeError(f"Estimated daily spend ${projected:.4f} exceeds cap ${settings.daily_budget:.2f}; request blocked.")
    with connect_db() as c:
        c.execute("INSERT OR IGNORE INTO spend VALUES(?,?,?,?)", (today(), kind, item_id, estimate))

def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def write_json(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")

def bounded_retry(fn, attempts=3, base=3, log=None):
    last = None
    for n in range(attempts):
        try:
            return fn()
        except Exception as exc:
            last = exc
            if n == attempts - 1:
                break
            delay = base * (2 ** n)
            if log:
                log.warning("Request failed (%s); retrying in %ss", exc, delay)
            time.sleep(delay)
    raise last
