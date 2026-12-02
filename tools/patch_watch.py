"""Warn when a Victoria 3 update is coming or has landed.

The 1.15 changelog was posted a week before release, and the open beta weeks
before that. This reads Steam's news feed and prints one ALERT line for
each thing worth acting on, so patch day can start before players see the
game's "Unsupported Mods Detected" popup.

    python tools/patch_watch.py                    (prints ALERT lines, or QUIET)
    python tools/patch_watch.py --ported 1.15.0    (pretend, to test the alert)

Alerts on:
  - Steam news naming a game version newer than the last one ported to
  - an installed game newer than the last one ported to
"The last one ported to" is reference/vanilla/PORTED_VERSION, which
patch_day.py --apply writes. Hotfixes alert too (1.15.3 after 1.15.2): until
2026-12-02 they stayed quiet, since `1.15.*` already declares them, but 1.15.1,
1.15.2 and 1.15.3 each changed the market panel that Smart Treaties copies,
and 1.15.3's Straits tab was only found by chance. Reads and prints only;
nothing here touches the mods.
"""
import argparse
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
APP_ID = 529340
NEWS = (f"https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/"
        f"?appid={APP_ID}&count=30&maxlength=300&format=json")
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Victoria 3")
PORTED = REPO / "reference" / "vanilla" / "PORTED_VERSION"
OFFICIAL_FEED = "steam_community_announcements"
# 2 to 3 digits after "1." would be a date or a price, not a game version.
VERSION = re.compile(r"(?<![\d.])1\.(\d{1,2})(?:\.(\d+))?(?![\d%])")


def parse(text: str) -> tuple[int, int, int]:
    """'1.15.3' -> (1, 15, 3); '1.15' -> (1, 15, 0)."""
    m = VERSION.search(text)
    if not m:
        raise ValueError(f"not a game version: {text!r}")
    return 1, int(m.group(1)), int(m.group(2) or 0)


def show(v: tuple[int, int, int]) -> str:
    return ".".join(map(str, v))


def ported_version() -> tuple[int, int, int]:
    return parse(PORTED.read_text(encoding="utf-8").strip())


def news_items() -> list[dict]:
    request = urllib.request.Request(NEWS, headers={"User-Agent": "vic3mods-patch-watch"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["appnews"]["newsitems"]


def news_alerts(ported: tuple[int, int, int]) -> list[str]:
    alerts = []
    for item in news_items():
        if item.get("feedname") != OFFICIAL_FEED:
            continue
        title = item["title"]
        named = {(1, int(a), int(b or 0)) for a, b in VERSION.findall(title)}
        newer = sorted(v for v in named if v > ported)
        if newer:
            date = datetime.fromtimestamp(item["date"], timezone.utc).date()
            alerts.append(f"ALERT: {show(newer[-1])} in Steam news, {date}: {title} {item.get('url', '')}")
    return alerts


def installed_alert(ported: tuple[int, int, int]) -> str | None:
    settings = INSTALL / "launcher" / "launcher-settings.json"
    if not settings.is_file():
        return None
    raw = json.loads(settings.read_text(encoding="utf-8"))["rawVersion"]
    if parse(raw) > ported:
        return (f"ALERT: game {raw} is installed, the mods were last ported to {show(ported)}. "
                f"Run python tools/patch_day.py")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ported", help="pretend the mods were last ported to this version, such as 1.15.0")
    # the old flag (minor version only), kept so a routine prompt naming it still runs
    parser.add_argument("--supported", help=argparse.SUPPRESS)
    args = parser.parse_args()
    pretend = args.ported or args.supported
    ported = parse(pretend) if pretend else ported_version()
    alerts = [a for a in [installed_alert(ported)] if a] + news_alerts(ported)
    for line in alerts:
        print(line.encode("ascii", "replace").decode())
    if not alerts:
        print(f"QUIET: nothing newer than {show(ported)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
