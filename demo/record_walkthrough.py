"""Record the narrated walkthrough video, demo/walkthrough.mp4.

Optional tooling: the app and the tests never need it. It needs macOS (for `say`),
FFmpeg on PATH, and Playwright with Chromium:

    uv pip install --python .venv/bin/python playwright
    .venv/bin/python -m playwright install chromium
    .venv/bin/python demo/record_walkthrough.py

It seeds a fresh store in a temporary folder and serves it on a spare local port. It
drives the README walkthrough in headless Chromium, speaks one narration line per
scene, and writes the video. The final scene stops the server and runs
graph/queries.cypher straight against the edited store with the Relate Python binding.
Set CHROMIUM to use a specific Chromium build, and pass --out to write elsewhere.
"""

import argparse
import json
import os
import socket
import subprocess
import tempfile
import time
from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PYTHON = ROOT / ".venv" / "bin" / "python"
WIDTH, HEIGHT, BAND = 1280, 760, 76
VOICE, RATE = "Samantha", 182
INK, BAND_COLOR, PAPER = "#203632", "#173129", "#fffcf4"

SCENES = [
    {
        "action": "start",
        "caption": "Who can step in for Frank?",
        "narration": "Before your family needs backup, find out which tasks each person has documented "
                     "permission to handle. This is Frank's care binder: ten federal tasks across four "
                     "agencies. All eight current tasks are covered in your records.",
    },
    {
        "action": "maya_away",
        "caption": "Maya is away. Two payment tasks lose coverage.",
        "narration": "Maya, the usual caregiver, is away. Social Security and VA payments change to "
                     "no one in your records, and each one says why: only the agency can appoint someone. "
                     "The Medicare call stays covered through Elena.",
    },
    {
        "action": "why_path",
        "caption": "Why? traces the graph path and marks where it breaks.",
        "narration": "Why traces the path in the graph: the task, the permission it requires, and Maya's "
                     "payee notice, where the chain breaks. Elena's advance designation is a near miss. "
                     "It is a preference, not an appointment. The last step links the official sources.",
    },
    {
        "action": "edit_medicare",
        "caption": "End Elena’s Medicare authorization on November 23.",
        "narration": "Now edit Elena's Medicare authorization from its Why panel. End it on November 23, "
                     "before the evaluation day. The call changes to check with Medicare. "
                     "Social Security does not move.",
    },
    {
        "action": "read_store",
        "caption": "The same Cypher query, run straight against the edited Relate file.",
        "narration": "Stop the app and run the same Cypher query straight against the edited Relate file. "
                     "The statuses match the page. Before your family needs backup, find out who can act.",
    },
]

QUERY_SNIPPET = """\
import json, sys, relate
db = relate.connect(sys.argv[1])
rows = db.execute(open("graph/queries.cypher").read()).data()
print(json.dumps([[row["id"], row["kind"], row["status"]] for row in rows]))
db.close()
"""


def spare_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def duration(path):
    output = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                             str(path)], check=True, capture_output=True, text=True).stdout
    return float(output)


def narrate(work):
    clips = []
    for number, scene in enumerate(SCENES, start=1):
        clip = work / f"narration-{number}.aiff"
        subprocess.run(["say", "-v", VOICE, "-r", str(RATE), "-o", str(clip), scene["narration"]], check=True)
        clips.append((clip, duration(clip)))
    return clips


def caption_images(browser, work):
    page = browser.new_page(viewport={"width": WIDTH, "height": BAND})
    images = []
    for number, scene in enumerate(SCENES, start=1):
        page.set_content(f"""<body style="margin:0;background:{BAND_COLOR};height:{BAND}px;display:grid;
            place-items:center;color:{PAPER};font:600 21px 'Helvetica Neue',Arial,sans-serif;
            letter-spacing:.005em">{escape(scene['caption'])}</body>""")
        image = work / f"caption-{number}.png"
        page.screenshot(path=str(image))
        images.append(image)
    page.close()
    return images


def query_card(rows, store_name):
    table = "\n".join(f"{task:<18}{kind:<11}{status}" for task, kind, status in rows)
    return f"""<body style="margin:0;background:{BAND_COLOR};color:#e9ede1;height:{HEIGHT}px;
        font:17px/1.55 Menlo,'SF Mono',monospace;padding:56px 72px;box-sizing:border-box">
        <h1 style="font:600 30px 'Iowan Old Style',Palatino,Georgia,serif;color:{PAPER};margin:0 0 26px">
        Reading the edited Relate store</h1>
        <pre style="margin:0 0 22px;color:#c9d6c6">$ .venv/bin/python
&gt;&gt;&gt; import relate
&gt;&gt;&gt; db = relate.connect("{escape(store_name)}")
&gt;&gt;&gt; rows = db.execute(open("graph/queries.cypher").read()).data()</pre>
        <pre style="margin:0;color:{PAPER}">{escape(f"{'Task':<18}{'Kind':<11}Status")}
{escape(table)}</pre></body>"""


def scroll_to(page, selector, offset=24):
    page.evaluate("([selector, offset]) => window.scrollTo({top: document.querySelector(selector)"
                  ".getBoundingClientRect().top + scrollY - offset, behavior: 'smooth'})", [selector, offset])


def record(browser, url, clips, work, stop_server, store):
    context = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT},
                                  record_video_dir=str(work), record_video_size={"width": WIDTH, "height": HEIGHT})
    page = context.new_page()
    page_created = time.monotonic()
    page.goto(url, wait_until="networkidle")
    page.wait_for_selector("#workspace:not([hidden])")
    page.wait_for_timeout(400)
    starts = []

    def scene(number, act):
        starts.append(time.monotonic() - page_created)
        began = time.monotonic()
        act()
        hold = clips[number][1] + 1.1 - (time.monotonic() - began)
        if hold > 0:
            page.wait_for_timeout(int(hold * 1000))

    def maya_away():
        page.wait_for_timeout(1200)
        page.click("#available-maya")
        page.wait_for_timeout(4200)
        page.click("#coverage a[href='#task-va-payments']")
        page.wait_for_timeout(4200)
        scroll_to(page, "#task-ssa-payments", 90)

    def why_path():
        page.click("button[aria-label='Why? Manage monthly Social Security payments']")
        page.wait_for_timeout(600)
        scroll_to(page, "#why-ssa-payments", 150)

    def edit_medicare():
        scroll_to(page, "#task-medicare-claims", 60)
        page.wait_for_timeout(1300)
        page.click("button[aria-label='Why? Discuss claims with 1-800-MEDICARE']")
        page.wait_for_timeout(900)
        scroll_to(page, "#why-medicare-claims", 140)
        page.wait_for_timeout(1300)
        page.click("#why-medicare-claims [data-record='medicare-claims']")
        page.wait_for_timeout(1200)
        page.click("input[name=end]")
        page.keyboard.type("11232026", delay=120)
        page.wait_for_timeout(900)
        page.click("#record-form .primary")
        page.wait_for_timeout(500)
        scroll_to(page, "#task-medicare-claims", 60)

    def read_store():
        stop_server()
        output = subprocess.run([str(PYTHON), "-c", QUERY_SNIPPET, str(store)], cwd=ROOT, check=True,
                                capture_output=True, text=True).stdout
        page.set_content(query_card(json.loads(output), store.name))

    actions = {"start": lambda: None, "maya_away": maya_away, "why_path": why_path,
               "edit_medicare": edit_medicare, "read_store": read_store}
    for number, planned in enumerate(SCENES):
        scene(number, actions[planned["action"]])
    total = time.monotonic() - page_created
    video = page.video.path()
    context.close()
    return Path(video), starts, total


def assemble(video, starts, total, clips, captions, out):
    trim = starts[0]
    ends = starts[1:] + [total]
    inputs = ["-i", str(video)]
    for image in captions:
        inputs += ["-loop", "1", "-i", str(image)]
    for clip, _ in clips:
        inputs += ["-i", str(clip)]
    graph = [f"[0:v]trim=start={trim:.3f},setpts=PTS-STARTPTS,pad={WIDTH}:{HEIGHT + BAND}:0:0:color={BAND_COLOR}[v0]"]
    for number, (start, end) in enumerate(zip(starts, ends), start=1):
        graph.append(f"[v{number - 1}][{number}:v]overlay=0:{HEIGHT}:enable='between(t,{start - trim:.3f},"
                     f"{end - trim:.3f})'[v{number}]")
    first_audio = 1 + len(captions)
    for number, start in enumerate(starts):
        delay = int((start - trim) * 1000) + 350
        graph.append(f"[{first_audio + number}:a]adelay={delay}|{delay}[a{number}]")
    graph.append("".join(f"[a{number}]" for number in range(len(starts)))
                 + f"amix=inputs={len(starts)}:normalize=0:duration=longest[audio]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(graph),
                    "-map", f"[v{len(starts)}]", "-map", "[audio]", "-t", f"{total - trim:.3f}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "slow",
                    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(out)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "demo" / "walkthrough.mp4")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        store = work / "family.rl"
        subprocess.run([str(PYTHON), "-m", "app.server", "seed", "--store", str(store)], cwd=ROOT, check=True)
        port = spare_port()
        server = subprocess.Popen([str(PYTHON), "-m", "app.server", "--port", str(port), "--store", str(store)],
                                  cwd=ROOT, stdout=subprocess.DEVNULL)
        try:
            clips = narrate(work)
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
                time.sleep(1.0)
                captions = caption_images(browser, work)

                def stop_server():
                    server.terminate()
                    server.wait(timeout=10)

                video, starts, total = record(browser, f"http://127.0.0.1:{port}/", clips, work, stop_server, store)
                browser.close()
            assemble(video, starts, total, clips, captions, args.out)
        finally:
            if server.poll() is None:
                server.terminate()
                server.wait(timeout=10)
    print(f"Wrote {args.out} ({duration(args.out):.1f} s)")


if __name__ == "__main__":
    main()
