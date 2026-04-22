import socket
import urllib.request
import urllib.error
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

SOCIAL_NETWORKS = {
    "Instagram":  "https://www.instagram.com/{}/",
    "Twitter/X":  "https://twitter.com/{}",
    "Facebook":   "https://www.facebook.com/{}",
    "TikTok":     "https://www.tiktok.com/@{}",
    "YouTube":    "https://www.youtube.com/@{}",
    "LinkedIn":   "https://www.linkedin.com/company/{}",
    "GitHub":     "https://github.com/{}",
}

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DomainChecker/1.0)"}


def check_domain(name, tld):
    try:
        socket.setdefaulttimeout(5)
        socket.gethostbyname(f"{name}.{tld}")
        return "tomado"
    except socket.gaierror:
        return "disponible"


def check_social(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=7) as resp:
            status = resp.status
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception:
        return "error"
    if status == 404:
        return "disponible"
    if status in (200, 301, 302):
        return "tomado"
    return "incierto"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/check")
def check():
    word = request.args.get("q", "").strip().lower()
    if not word:
        return jsonify({"error": "Ingresa un nombre"}), 400

    domains = {tld: check_domain(word, tld) for tld in ("com", "cl")}
    socials = {
        platform: {"status": check_social(tmpl.format(word)), "url": tmpl.format(word)}
        for platform, tmpl in SOCIAL_NETWORKS.items()
    }
    return jsonify({"word": word, "domains": domains, "socials": socials})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
