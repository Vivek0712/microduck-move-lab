"""Publish the page on GitHub Pages, for when the main address is down.   python infra/pages.py [--push]

Builds a copy of site/ that works from a subfolder and puts it on the gh-pages branch. site/ itself is not changed."""
import pathlib, re, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "infra/build-pages"; REPO = "Vivek0712/microduck-move-lab"
NEW = {"https://microduck.sparrowdecider.com": "https://vivek0712.github.io/microduck-move-lab", "https://brain.sparrowdecider.com": "https://vivek0712.github.io/microduck-brain-lab", "https://sparrowdecider.com": "https://github.com/sparrow-decider"}
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(ROOT / "site", OUT, ignore=shutil.ignore_patterns(".DS_Store")); (OUT / ".nojekyll").touch()


def change(name, *pairs):
    f = OUT / name; s = f.read_text()
    for a, b in pairs:
        if s.count(a) != 1: raise SystemExit(f"{name}: expected once, found {s.count(a)} times: {a[:70]}")
        s = s.replace(a, b)
    f.write_text(s)


# The live tests need our own server, so this copy shows the scored results only and says so.
LOCAL = 'The live tests are offline for now. Run them on your own computer: <a href="https://github.com/Vivek0712/microduck-move-lab">github.com/Vivek0712/microduck-move-lab</a>.'
EXTRA = {"index.html": [('<button class="solid" id="run">Test on 20 new randomized rollouts</button>', '<button class="solid" id="run" style="display:none">Test</button><p class="intro">' + LOCAL + '</p>'),
    ('A pack holds the edits, the test result and how to rebuild the policy. Drop one anywhere on this page to load it.', 'The link carries every edit, so anyone who opens it sees the same move.'), ('<h3>Pass it on, or bring one</h3>', '<h3>Pass it on</h3>'),
    ('<button id="down">', '<button id="down" style="display:none">'), ('<button id="up">', '<button id="up" style="display:none">'), ('Move the sliders above and test. The link you copy carries the whole move.', 'Move the sliders above. The link you copy carries the whole move.'),
    ('<li><button id="prompt" style="min-height:40px;padding:7px 15px">Copy the LLM prompt</button> and give it to any assistant that can call a web address. It explains the robot, the edits and the test.</li>', '<li style="display:none"><button id="prompt"></button></li>'),
    ('where you can also test any policy.onnx:', 'where you can test your moves and any policy.onnx, and copy a prompt that lets an LLM look for one:')],
  "app.js": [(" Press the test button to run your own.", ""), ("ready to test.", "with every edit."), ("from the link. Now test it.", "from the link."), ("async function take(f) { if (!f) return;", "async function take(f) { if (f) return say('Loading a file needs the lab on your own computer.', true); if (!f) return;"), ("The tests below still work.", "The results below still show.")],
  "blog/index.html": [("The page sends your edits to the simulator and plays back what happened. You can copy a link to your move, download it as a pack, or hand the prompt on the page to an LLM and let it look for one.", "The live tests are offline for now, so to test your edits, run the lab on your own computer.")]}
for f in [*OUT.glob("*.html"), *OUT.glob("*/index.html"), *OUT.glob("*.js"), *OUT.glob("*.css")]:
    up = "../" * (len(f.relative_to(OUT).parts) - 1); s = f.read_text()
    for a, b in NEW.items(): s = s.replace(a, b)
    if f.suffix == ".html": s = re.sub(r'(href|src|poster)="/(?!/)', lambda m: f'{m[1]}="{up or "./"}', s)
    if f.suffix == ".css": s = s.replace("url(/", "url(")
    if f.suffix == ".js": s = re.sub(r"(['`])/(data|vendor|media)/", r"\1\2/", s)
    f.write_text(s)
for name, pairs in EXTRA.items(): change(name, *pairs)
print("built", OUT)
if "--push" in sys.argv:
    git = lambda *a: subprocess.run(["git", *a], cwd=OUT, check=True)
    git("init", "-q", "-b", "gh-pages"); git("add", "-A"); git("commit", "-qm", "The page, for GitHub Pages"); git("push", "-qf", f"https://github.com/{REPO}.git", "gh-pages"); shutil.rmtree(OUT / ".git"); print("pushed to gh-pages")
