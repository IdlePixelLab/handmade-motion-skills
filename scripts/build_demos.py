"""Bundle the two matching stand-alone HTML players with an offline bilingual programme."""

import argparse
from base64 import b64encode
from pathlib import Path
from string import Template
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def card(filename, poster, label, duration, zh, en, action, help_text, caption):
    return f"""<a href="{filename}">
<span class="photo"><img src="data:image/jpeg;base64,{poster}" alt=""></span>
<div class="inside">
<div class="meta"><span>{label}</span><span>{duration} s</span></div>
<h2>{zh} <span lang="en">{en}</span></h2>
<p>{action}</p><p lang="en">{help_text}</p>
<div class="ticket"><span>{caption}</span><i aria-hidden="true">→</i></div>
</div>
</a>"""


def jpg(path):
    return b64encode(path.read_bytes()).decode("ascii")


def build(felt, clay, output, full):
    if full:
        titles = ("星星邮车", "一捏就开园")
        names = ("star-post.html", "clay-park.html")
        kind, issue, section = "films", "02 / FILMS", "两部短片"
        photo = jpg(DOCS / "stage.jpg")
        cards = (
            card(
                names[0],
                photo,
                "01 · Needle felt",
                18,
                titles[0],
                "Star Post",
                "选「亲手戳毡」的最后一团白毛。按住，再松手，等小兔的帽子落下来。",
                "Choose 亲手戳毡 and the last white tuft. Hold, release and watch the postman's cap settle.",
                "送出第一封信",
            ),
            card(
                names[1],
                photo,
                "02 · Clay",
                22,
                titles[1],
                "Clay Park",
                "选「亲手捏」的第五段。按住木章，等红泥挤到边缘，松手看花窗。",
                "Choose 亲手捏 and step five. Hold the stamp down and release it to reveal the rosette.",
                "盖一扇花窗",
            ),
        )
    else:
        titles = ("一团毛醒了", "捏一颗草莓")
        names = ("felt-rabbit.html", "clay-berry.html")
        kind, issue, section = "studies", "01 / STUDIES", "两次小练习"
        cards = (
            card(
                names[0],
                jpg(DOCS / "rabbit.jpg"),
                "01 · Needle felt",
                9,
                titles[0],
                "First Breath",
                "点「亲手戳毡」，再点画面。五针之后，小兔会把红心戴在胸前。",
                "Choose 亲手戳毡, then tap the scene five times. Watch the rabbit's ears pop up.",
                "戳一只小兔",
            ),
            card(
                names[1],
                jpg(ROOT / "skills/clay-theatre/references/gallery/berry.jpg"),
                "02 · Clay",
                3,
                titles[1],
                "Strawberry",
                "点「亲手捏」。捏出果尖，按下小籽，轻轻向上提起绿叶。",
                "Choose 亲手捏. Pinch the tip, hold to press in the seeds and pull the leaves up.",
                "捏一颗草莓",
            ),
        )
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    index = Template((DOCS / "program.html.in").read_text(encoding="utf-8")).substitute(
        section=section,
        kind=kind,
        issue=issue,
        cards="\n".join(cards),
        license=license_text,
    )
    files = {"START.html": index.encode("utf-8"), "LICENSE": license_text.encode("utf-8")}
    for src, name, title in zip((felt, clay), names, titles):
        data = src.read_bytes()
        if title.encode() not in data or b"@@" in data or license_text.strip().encode() not in data:
            raise ValueError(f"Expected a matching, complete player with its license: {src}")
        files[name] = data
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x") as archive:
        for rel, data in files.items():
            entry = ZipInfo(f"handmade-motion-{kind}/{rel}", (2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, ZIP_DEFLATED, compresslevel=6)
    print(output.name, round(output.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("felt", type=Path, help="First Breath, or Star Post with --full")
    ap.add_argument("clay", type=Path, help="Strawberry, or Clay Park with --full")
    ap.add_argument("output", type=Path, help="New .zip file")
    ap.add_argument("--full", action="store_true", help="Use the longer double bill")
    args = ap.parse_args()
    try:
        build(args.felt, args.clay, args.output, args.full)
    except (OSError, ValueError) as error:
        ap.error(str(error))
