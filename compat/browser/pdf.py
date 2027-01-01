"""See check-pdf."""
import glob, json, os, re, subprocess, sys, unicodedata

import numpy
import pikepdf
import pypdfium2
from PIL import Image

problems = []
pages = 0
# Blocks are drawn as shapes. Readers disagree about where spaces are, so only the letters count.
letters = lambda text: re.sub(r"[\s\u2580-\u259f\ufe0e\ufe0f\u200b-\u200d\xad]", "", unicodedata.normalize("NFC", text.replace("\ufffe", "-")))


def look(picture, grid):
    """How bright each part of a page is. Fonts differ, so letters can't be compared one by one."""
    return numpy.asarray(picture.convert("RGB").resize(grid, Image.BOX), float)


for expected in sorted(glob.glob("build/browser/*.json")):
    name = os.path.basename(expected)[:-5]
    want = json.load(open(expected))
    out = f"build/browser/{name}.pdf"
    run = subprocess.run(["build/bloodpoint", "-e", open(f"build/browser/{name}.path").read(), "-o", out],
                         capture_output=True, text=True, env={**os.environ, "XDG_CONFIG_HOME": "/var/empty"})
    if run.returncode:
        problems.append(f"{name}: {run.stderr}")
        continue
    with pikepdf.open(out) as pdf:
        problems += [f"{name}: {p}" for p in pdf.check_pdf_syntax()]
        if len(pdf.pages) != len(want):
            problems.append(f"{name}: {len(pdf.pages)} pages instead of {len(want)}")
        links = [[str(a.A.URI) for a in page.obj.get("/Annots", [])] for page in pdf.pages]
        if len(pdf.open_outline().root) != len(want):
            problems.append(f"{name}: not every slide is in the list of slides")
        for page in pdf.pages:
            for font in page.Resources.Font.values():
                if font.Subtype == "/Type0" and "/FontFile2" not in font.DescendantFonts[0].FontDescriptor:
                    problems.append(f"{name}: a font isn't in the file")
    document = pypdfium2.PdfDocument(out)
    for i, page in enumerate(want):
        pages += 1
        text = document[i].get_textpage().get_text_range()
        if sorted(letters(text)) != sorted(letters(page["text"])):
            problems.append(f"{name} page {i + 1}:\n  got  {letters(text)}\n  want {letters(page['text'])}")
        if links[i] != page["links"]:
            problems.append(f"{name} page {i + 1} links: {links[i]} instead of {page['links']}")
        if os.environ["CHROME"]:
            document[i].render(scale=5 / 3).to_pil().save(f"build/browser/{name}-{i + 1}.pdf.png")

# Pictures of every slide in the browser, all on one page to only start it once.
if os.environ["CHROME"]:
    shots = sorted(glob.glob("build/browser/*.pdf.png"))
    side = 40
    frames = "".join(
        f'<iframe src="browser/{os.path.basename(s)[:-8].rsplit("-", 1)[0]}.html#{os.path.basename(s)[:-8].rsplit("-", 1)[1]}.99" '
        f'style="width:960px;height:540px;border:0;display:block"></iframe>' for s in shots)
    open("build/all.html", "w").write(f"<body style='margin:0'>{frames}")
    subprocess.run([os.environ["CHROME"], "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files",
                    f"--window-size=960,{540 * len(shots)}", "--virtual-time-budget=20000", "--screenshot=build/all.png",
                    "--user-data-dir=build/browser/profile", f"file://{os.getcwd()}/build/all.html"], capture_output=True)
    everything = Image.open("build/all.png")
    for i, shot in enumerate(shots):
        # 32 by 18 squares of 30 points each.
        browser = look(everything.crop((0, 540 * i, 960, 540 * (i + 1))), (32, 18))
        ours = look(Image.open(shot), (32, 18))
        difference = numpy.abs(browser - ours).max(axis=2)
        if difference.max() > 60 or difference.mean() > 4:
            y, x = numpy.unravel_index(difference.argmax(), difference.shape)
            problems.append(f"{shot} differs from the browser: {difference.max():.0f} at {x},{y}, {difference.mean():.1f} on average")

for problem in problems[:20]:
    print(problem[:1200])
print(f"PDF: {pages} pages, {len(problems)} problems")
sys.exit(bool(problems))
