"""See check-remote."""
import fcntl, json, os, pty, re, select, socket, struct, subprocess, sys, termios, time, urllib.request

import cv2
import numpy
import pyte
import websocket

problems = []


def check(what, ok):
    if not ok:
        problems.append(what)
        print("FAILED:", what)


class Window:
    def __init__(self, *args, rows=40, columns=120):
        self.screen = pyte.Screen(columns, rows)
        self.stream = pyte.ByteStream(self.screen)
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.environ.update(TERM="xterm-256color", COLORTERM="truecolor", XDG_CONFIG_HOME="/var/empty")
            time.sleep(0.2)
            os.execv("build/bloodpoint", ["bloodpoint", *args])
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, columns, columns * 10, rows * 20))
        self.open = True

    def read(self, seconds=0.1):
        end = time.time() + seconds
        while time.time() < end and self.open:
            if select.select([self.fd], [], [], 0.02)[0]:
                try:
                    data = os.read(self.fd, 65536)
                except OSError:
                    data = b""
                self.open = bool(data)
                # The answer to "are you a terminal", without any extras. pyte doesn't know some of the rest.
                if b"\x1b[c" in data:
                    os.write(self.fd, b"\x1b[?62c")
                self.stream.feed(re.sub(rb"\x1b\](?:[^\x1b\x07]*)(?:\x07|\x1b\\)|\x1b_[^\x1b]*\x1b\\|\x1b\[[>=?][0-9;$]*[a-zA-Z]", b"", data))

    def shows(self, text, seconds=5):
        end = time.time() + seconds
        while time.time() < end:
            if any(text in row for row in self.screen.display):
                return True
            self.read(0.05)
        return False

    def press(self, keys):
        os.write(self.fd, keys.encode())

    def picture(self):
        """The screen as black and white squares, two for each cell."""
        out = numpy.full((self.screen.lines * 2, self.screen.columns), 128, numpy.uint8)
        light = lambda color: 255 if color == "ffffff" else 0 if color == "000000" else 60
        for y in range(self.screen.lines):
            for x in range(self.screen.columns):
                c = self.screen.buffer[y][x]
                out[y * 2 + 1][x] = light(c.bg)
                out[y * 2][x] = light(c.fg) if c.data == "▀" else light(c.bg)
        return cv2.resize(out, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)

    def code(self):
        end = time.time() + 5
        while time.time() < end:
            self.read(0.1)
            found = cv2.QRCodeDetector().detectAndDecode(self.picture())[0]
            if found:
                return found
        return ""


class Phone:
    """A tab of a real browser, the size of a phone."""

    def __init__(self, url):
        self.chrome = subprocess.Popen(
            [os.environ["CHROME"], "--headless", "--disable-gpu", "--no-sandbox", "--remote-debugging-port=0", "--remote-allow-origins=*",
             "--user-data-dir=build/remote-profile", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        for line in self.chrome.stderr:
            if match := re.search(r"ws://[^/]+", line):
                base = match[0].replace("ws:", "http:")
                break
        tab = next(t for t in json.load(urllib.request.urlopen(base + "/json")) if t["type"] == "page")
        self.socket = websocket.create_connection(tab["webSocketDebuggerUrl"])
        self.count = 0
        self.send("Emulation.setDeviceMetricsOverride", width=390, height=844, deviceScaleFactor=3, mobile=True)
        self.send("Page.navigate", url=url)

    def send(self, method, **params):
        self.count += 1
        self.socket.send(json.dumps({"id": self.count, "method": method, "params": params}))
        while True:
            answer = json.loads(self.socket.recv())
            if answer.get("id") == self.count:
                return answer.get("result", {})

    def run(self, code):
        return self.send("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True).get("result", {}).get("value")

    def shows(self, text, seconds=5):
        end = time.time() + seconds
        while time.time() < end:
            if text in (self.run("document.body.innerText") or ""):
                return True
            time.sleep(0.05)
        print("the phone shows:", self.run("document.body.innerText"))
        return False

    def picture(self, path):
        import base64
        open(path, "wb").write(base64.b64decode(self.send("Page.captureScreenshot")["data"]))

    def close(self):
        self.socket.close()
        self.chrome.kill()


def raw(host, text):
    """Sends bytes as they are, and returns the answer."""
    address, port = host.split(":")
    with socket.create_connection((address, int(port)), timeout=5) as s:
        s.sendall(text.encode())
        out = b""
        try:
            while data := s.recv(65536):
                out += data
        except (TimeoutError, ConnectionResetError):
            pass
    return out.decode()


os.makedirs("build/screens", exist_ok=True)
deck = "build/screens/remote.md"
slides = [f"Slide {n}\n===\n\n<!-- speaker_note: note number {n} -->\n\ntext {n}" for n in range(1, 8)]
open(deck, "w").write("\n\n<!-- end_slide -->\n\n".join(slides) + "\n")

# Nothing listens unless asked.
quiet = Window(deck)
check("a talk without --remote starts", quiet.shows("text 1"))
listening = subprocess.run(["lsof", "-nP", "-a", "-p", str(quiet.pid), "-iTCP"], capture_output=True, text=True).stdout
check("nothing listens unless asked", "LISTEN" not in listening)
quiet.press("q")

talk = Window("-P", deck)
check("the talk starts", talk.shows("text 1"))
mine = Window("--presenter", "--remote-address", "127.0.0.1", deck)
url = mine.code()
check(f"the code can be read: {url!r}", re.fullmatch(r"http://127\.0\.0\.1:\d+/#[\w-]{22}", url))
if problems:
    sys.exit(1)
host, secret = url[7:].split("/#")
check("the audience doesn't see the code", not cv2.QRCodeDetector().detectAndDecode(talk.picture())[0])

import threading
running = True


def pump():
    # Terminals read all the time.
    while running:
        talk.read(0.02)
        mine.read(0.02)


threading.Thread(target=pump, daemon=True).start()
wait = lambda window, text: next((True for _ in range(100) if any(text in r for r in window.screen.display) or time.sleep(0.05)), False)

phone = Phone(url)
check("the phone shows the notes", phone.shows("note number 1"))
check("the phone shows what is next", phone.shows("Next: Slide 2"))
check("the secret leaves the address bar", phone.run("location.href") == f"http://{host}/")
check("the code is gone", wait(mine, "note number 1"))
phone.run("document.getElementById('next').click()")
check("a tap moves the talk", wait(talk, "text 2") and phone.shows("note number 2"))
phone.picture("build/remote-phone.png")
# Two taps before the first is answered, as from a nervous thumb.
phone.run("document.getElementById('next').click(); document.getElementById('next').click()")
check("a double tap moves once", wait(talk, "text 3") and phone.shows("note number 3"))
time.sleep(0.5)
check("and stays there", any("text 3" in row for row in talk.screen.display))
# An answer gets lost on the way: the tap did arrive, and the page sends it again.
phone.run("""(() => { const real = fetch; let lost = false;
  window.fetch = async (...args) => { const r = await real(...args); if (args[0] === '/tap' && !lost) { lost = true; throw new Error('lost') } return r } })()""")
phone.run("document.getElementById('next').click()")
check("a lost answer doesn't skip a slide", wait(talk, "text 4") and phone.shows("note number 4"))
time.sleep(0.5)
check("and stays there too", any("text 4" in row for row in talk.screen.display))
phone.run("document.getElementById('back').click()")
check("back works", wait(talk, "text 3") and phone.shows("note number 3"))
phone.run("document.getElementById('timer').click()")
check("the time stops", phone.shows("⏸") and wait(mine, "(stopped)"))
phone.send("Page.reload")
check("reloading the page keeps working", phone.shows("note number 3"))

key = phone.run("sessionStorage.getItem('key')")
request = lambda path, headers, body="", method="POST": raw(host, f"{method} {path} HTTP/1.1\r\n" + "".join(f"{h}\r\n" for h in headers) + f"Content-Length: {len(body)}\r\n\r\n{body}")
good = [f"Host: {host}", f"Origin: http://{host}", f"X-Bloodpoint: {key}"]
check("the key itself works", "note number 3" in request("/state", good))
tap = '{"what":"next","slide":2,"step":0}'
for what, answer in {
    "a used code": request("/pair", good, secret),
    "no key": request("/tap", good[:2], tap),
    "a wrong key": request("/tap", good[:2] + ["X-Bloodpoint: AAAAAAAAAAAAAAAAAAAAAA"], tap),
    "the secret as a key": request("/tap", good[:2] + [f"X-Bloodpoint: {secret}"], tap),
    "another website": request("/tap", [good[0], "Origin: https://evil.example", good[2]], tap),
    "another name for us": request("/tap", ["Host: evil.example", good[1], good[2]], tap),
    "a question about permission": request("/tap", good, "", "OPTIONS"),
}.items():
    check(f"{what} is refused: {answer[:60]!r}", answer.startswith("HTTP/1.1 40") and "note" not in answer and "Access-Control" not in answer)

# Many silent connections, and a slow one, don't stop the talk or the phone for long.
idle = [socket.create_connection((host.split(":")[0], int(host.split(":")[1]))) for _ in range(40)]
idle[0].sendall(b"POST /tap HTTP/1.1\r\nHo")
mine.press("l")
check("the talk goes on while someone clogs the port", wait(talk, "text 4"))
check("the phone comes back by itself", phone.shows("note number 4", 12))
for s in idle:
    s.close()

# A new code replaces the phone.
mine.press("R")
running = False
time.sleep(0.1)
second = mine.code()
check("R shows a new code", second and second != url)
running = True
threading.Thread(target=pump, daemon=True).start()
mine.press("\x1b")
time.sleep(0.5)
check("a hidden code is refused", request("/pair", good, second.split("#")[-1]).startswith("HTTP/1.1 403"))
check("the phone still works after that", "note number 4" in request("/state", good))
mine.press("q")
time.sleep(0.7)
check("both windows close", not talk.open and not mine.open)
try:
    raw(host, "GET / HTTP/1.1\r\n\r\n")
    check("nothing listens after the talk", False)
except OSError:
    pass
phone.close()
print("Remote: all checks passed" if not problems else f"{len(problems)} problems")
sys.exit(bool(problems))
