"""Writes site/index.html (English) and site/de/index.html (German) from one template. Run: python tools/make_site.py"""
import json, pathlib, html
SITE = pathlib.Path(__file__).parent.parent / "site"
URL, REPO = "https://realdoy.github.io/seek-phone/", "https://github.com/Realdoy/seek-phone"
WISH = "https://github.com/Realdoy/seek-phone/issues/1"
DONATE = "https://ko-fi.com/realdoy"  # address of the donate page; while it is empty, the site shows no donate button
DISCORD = "https://discord.gg/Snkk3RZRbJ"
SEEK = "https://realdoy.github.io/seek/"
PLANE = '<path d="M0 98 234 0 143 221 118 146 36 200 122 110 141 167 147 80Z"/>'
ASK = f"Set up {REPO} for me"
CLONE = f"git clone {REPO}\ncd seek-phone\n./setup.sh"

T = {
"en": dict(
  title="Seek Phone: real phone calls with Claude, on your own server",
  desc="Claude calls you when it's done, and you can call Claude any time. Free and open source, runs in Docker on your own server, with no phone company and no price per minute.",
  h1="Claude calls you when it’s done.",
  sub="And you can call Claude, any time. Real calls on your phone, run by your own little server. No phone company, no price per minute.",
  go="Set it up", code="View on GitHub",
  card="Example call", play="Play the call", stop="Stop", c="Claude", y="You", cardnote="Claude speaks with Seek Phone’s own voice. The other voice is computer-made too.",
  lines=["Hi, this is Claude. Your build is finished, and all 42 tests pass. Should I publish it today, or tomorrow?", "Tomorrow morning, please. And turn off the lights in the office.", "Sure, tomorrow morning. And the office lights are off.", "Perfect. Thanks, bye!", "Talk to you later. Bye!"],
  can="What you can do on a call",
  cans=[("Get the news", "A long task is finished, or Claude is stuck on a question. It rings, tells you, and takes your answer back to work. Type /seek-phone in a chat and that chat always calls."),
        ("Just talk", "English or German, and it follows when you switch. Talk over it and it stops. Cough and it carries on."),
        ("Show it something", "Turn on your camera in the call and ask what you’re looking at."),
        ("Ask for a call later", "“Call me back in ten minutes.” It does. It can also send you links and remember things for next time."),
        ("Run your home", "Lights, blinds and music through Home Assistant. It asks first before locks, alarms or heating."),
        ("Use your Windows PC", "Open apps, find a document, look something up in Gmail, or have a whole task done while you’re out. It can ring by itself when a Claude chat there needs you.")],
  setup="Set it up", setuplead="The easy way: give Claude the link. It reads the guide and does the work.",
  s1="Paste this into Claude Code", s1p="Claude checks your server, installs everything and tests it. You make two free Linphone accounts and type your passwords yourself.",
  s1n="In the normal Claude chat it works too. There Claude can’t reach your server, so it tells you what to type, step by step.",
  s2="Or type it yourself, on your server", s2p="It asks a few questions, builds everything and tells you when the phone is online.", copy="Copy", copied="Copied",
  need="What you need", needs=[("Your own server", "Any computer with Linux and Docker that stays on: a mini PC, an old PC, a virtual machine. Intel or AMD, about 3 GB of free memory, no graphics card."),
        ("A paid Claude plan", "Calls run through Claude Code with your own plan and count towards its limits."),
        ("The free Linphone app", "On your iPhone or Android phone, with two free accounts: one for you, one for Claude.")],
  wish="No server of your own?", wishgo="Tell me if you’d want it without one", give="Donate", givep="Seek Phone is free. If it helps you, you can support it.",
  safe="Who decides what", col=["Claude just does it", "Claude asks first", "Never by phone"],
  rules=[["Lights and music", "Opening apps and files", "Finding and reading documents", "Reading emails", "Telling you what your Claude chats are doing"], ["Deleting or changing files", "Installing something", "Sending something from your PC", "Locks, alarms, heating"], ["Passwords", "Payments", "Security settings"]],
  safep="Only your own Linphone address gets through; everyone else is hung up on. Speech is turned into text on your server, and only the text goes to Claude, plus a picture if your camera is on. Claude can still make mistakes, so connect only what you’re comfortable with.",
  faq="Questions", faqs=[("Is it really free?", "The software and the calls are. You need a paid Claude plan and a computer that stays on."),
        ("Does it get a real phone number?", "No. Calls go over the internet through the Linphone app, and ring like a normal call. That’s why there is no phone company and no bill."),
        ("Does it work without my own server?", "No. Something has to stay awake to pick up. An old PC with Linux is enough."),
        ("Does it run on a Raspberry Pi?", "It may, but nobody has tested it yet. Intel and AMD computers work."),
        ("Is this made by Anthropic?", "No. It’s an independent project by Seek that uses Claude Code.")],
  foot="Seek Phone is made by Seek, which also makes the Seek browser. It’s an independent project. Not made by, connected to or endorsed by Anthropic or Belledonne Communications (Linphone). Claude is a trademark of Anthropic.",
  by="by", other="Deutsch", src="Source code", lic="MIT licence"),
"de": dict(
  title="Seek Phone: richtig telefonieren mit Claude, auf deinem eigenen Server",
  desc="Claude ruft dich an, wenn es fertig ist, und du kannst Claude jederzeit anrufen. Kostenlos und Open Source, läuft in Docker auf deinem eigenen Server, ohne Telefonanbieter und ohne Minutenpreis.",
  h1="Claude ruft dich an, wenn es fertig ist.",
  sub="Und du kannst Claude anrufen, jederzeit. Echte Anrufe auf deinem Handy, über deinen eigenen kleinen Server. Kein Telefonanbieter, kein Minutenpreis.",
  go="Einrichten", code="Auf GitHub ansehen",
  card="Beispielanruf", play="Anruf abspielen", stop="Stopp", c="Claude", y="Du", cardnote="Claude spricht mit der Stimme von Seek Phone. Auch die andere Stimme ist vom Computer.",
  lines=["Hallo, hier ist Claude. Dein Build ist fertig und alle 42 Tests laufen durch. Soll ich ihn heute veröffentlichen oder morgen?", "Morgen früh, bitte. Und mach das Licht im Büro aus.", "Alles klar, morgen früh. Und das Licht im Büro ist aus.", "Perfekt. Danke, tschüss!", "Bis später. Tschüss!"],
  can="Was du am Telefon machen kannst",
  cans=[("Neuigkeiten hören", "Eine lange Aufgabe ist fertig, oder Claude hat eine Frage. Es klingelt, Claude erzählt und arbeitet mit deiner Antwort weiter. Tippst du /seek-phone in einen Chat, ruft dieser Chat immer an."),
        ("Einfach reden", "Deutsch oder Englisch, auch mittendrin gewechselt. Redest du dazwischen, hört Claude auf. Hustest du, redet es weiter."),
        ("Etwas zeigen", "Mach im Anruf die Kamera an und frag, was da zu sehen ist."),
        ("Später anrufen lassen", "„Ruf mich in zehn Minuten zurück.“ Macht es. Es schickt dir auch Links und merkt sich Dinge fürs nächste Mal."),
        ("Dein Zuhause steuern", "Licht, Rollläden und Musik über Home Assistant. Vor Schlössern, Alarm und Heizung fragt es erst."),
        ("Deinen Windows-PC nutzen", "Apps öffnen, ein Dokument finden, in Gmail nachsehen oder eine ganze Aufgabe erledigen lassen, während du unterwegs bist. Es kann von selbst anrufen, wenn ein Claude-Chat dort dich braucht.")],
  setup="Einrichten", setuplead="Der einfache Weg: Gib Claude den Link. Es liest die Anleitung und macht die Arbeit.",
  s1="Füge das in Claude Code ein", s1p="Claude prüft deinen Server, installiert alles und testet es. Du machst zwei kostenlose Linphone-Konten und tippst deine Passwörter selbst ein.",
  s1n="Im normalen Claude-Chat geht es auch. Dort kommt Claude nicht an deinen Server, also sagt es dir Schritt für Schritt, was du eintippen musst.",
  s2="Oder selbst eintippen, auf deinem Server", s2p="Es stellt ein paar Fragen, baut alles und sagt dir, wenn das Telefon online ist.", copy="Kopieren", copied="Kopiert",
  need="Was du brauchst", needs=[("Einen eigenen Server", "Ein Computer mit Linux und Docker, der anbleibt: Mini-PC, alter PC oder virtuelle Maschine. Intel oder AMD, etwa 3 GB freier Arbeitsspeicher, keine Grafikkarte."),
        ("Ein bezahltes Claude-Abo", "Anrufe laufen über Claude Code mit deinem eigenen Abo und zählen zu dessen Limits."),
        ("Die kostenlose Linphone-App", "Auf deinem iPhone oder Android-Handy, mit zwei kostenlosen Konten: eins für dich, eins für Claude.")],
  wish="Du hast keinen eigenen Server?", wishgo="Sag mir, ob du es ohne haben möchtest", give="Spenden", givep="Seek Phone ist kostenlos. Wenn es dir hilft, kannst du es unterstützen.",
  safe="Wer was entscheidet", col=["Macht Claude einfach", "Da fragt Claude erst", "Nie am Telefon"],
  rules=[["Licht und Musik", "Apps und Dateien öffnen", "Dokumente finden und lesen", "E-Mails lesen", "Sagen, was deine Claude-Chats machen"], ["Dateien löschen oder ändern", "Etwas installieren", "Etwas vom PC verschicken", "Schlösser, Alarm, Heizung"], ["Passwörter", "Bezahlen", "Sicherheitseinstellungen"]],
  safep="Nur deine eigene Linphone-Adresse kommt durch, bei allen anderen wird aufgelegt. Sprache wird auf deinem Server zu Text, und nur der Text geht an Claude, dazu ein Bild, wenn deine Kamera an ist. Claude kann trotzdem Fehler machen. Verbinde also nur, womit du dich wohlfühlst.",
  faq="Fragen", faqs=[("Ist das wirklich kostenlos?", "Die Software und die Anrufe ja. Du brauchst ein bezahltes Claude-Abo und einen Computer, der anbleibt."),
        ("Bekommt Claude eine echte Telefonnummer?", "Nein. Die Anrufe laufen über das Internet und die Linphone-App und klingeln wie ein normaler Anruf. Darum gibt es keinen Anbieter und keine Rechnung."),
        ("Geht das ohne eigenen Server?", "Nein. Etwas muss wach bleiben, um abzuheben. Ein alter PC mit Linux reicht."),
        ("Läuft es auf einem Raspberry Pi?", "Vielleicht, aber das hat noch niemand getestet. Computer mit Intel oder AMD gehen."),
        ("Ist das von Anthropic?", "Nein. Es ist ein unabhängiges Projekt von Seek, das Claude Code benutzt.")],
  foot="Seek Phone ist von Seek, von dem auch der Seek-Browser kommt. Es ist ein unabhängiges Projekt. Nicht von Anthropic oder Belledonne Communications (Linphone) gemacht, nicht mit ihnen verbunden und nicht von ihnen empfohlen. Claude ist eine Marke von Anthropic.",
  by="von", other="English", src="Quellcode", lic="MIT-Lizenz"),
}
# where each line of the sample call starts, in seconds
AT = {"en": [0, 7.28, 12.53, 16.54, 18.93], "de": [0, 8.02, 12.63, 16.75, 19.55]}
e = html.escape
HANDSET = '<path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.500c.6 0 1 .4 1 1 0 1.200.2 2.400.6 3.600.1.3 0 .7-.2 1z"/>'


def page(l):
    t, p = T[l], "" if l == "en" else "../"
    here = URL + ("" if l == "en" else "de/")
    ld = [{"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Seek Phone", "description": t["desc"], "applicationCategory": "CommunicationApplication",
           "operatingSystem": "Linux (Docker)", "url": here, "image": URL + "og.jpg", "license": "https://opensource.org/licenses/MIT", "isAccessibleForFree": True,
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "author": {"@type": "Person", "name": "Realdoy", "url": "https://github.com/Realdoy"}, "inLanguage": l, "sameAs": [REPO]},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faqs"]]}]
    lines = "\n".join(f'<li class="{"me" if i in (1, 3) else "claude"}" data-at="{AT[l][i]}"><b>{t["y"] if i in (1, 3) else t["c"]}</b><span>{e(x)}</span></li>' for i, x in enumerate(t["lines"]))
    give = f'<section class="give"><p>{t["givep"]}</p><a class="btn" href="{DONATE}">{t["give"]}</a></section>\n' if DONATE else ""
    return f"""<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{here}">
<link rel="alternate" hreflang="en" href="{URL}">
<link rel="alternate" hreflang="de" href="{URL}de/">
<link rel="alternate" hreflang="x-default" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Seek Phone">
<meta property="og:url" content="{here}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["desc"])}">
<meta property="og:image" content="{URL}og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#eef3f0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0c1411" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{p}icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{p}icon.png">
<link rel="preload" href="{p}fonts/bricolage.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header>
<a class="brand" href="./"><svg viewBox="0 0 24 24" aria-hidden="true">{HANDSET}</svg>Seek Phone</a><a class="by" href="{SEEK}{"" if l == "en" else "de/"}">{t["by"]} <svg viewBox="0 0 234 221" aria-hidden="true">{PLANE}</svg>Seek</a>
<nav><a href="{"de/" if l == "en" else "../"}" lang="{"de" if l == "en" else "en"}" hreflang="{"de" if l == "en" else "en"}">{t["other"]}</a><a href="{REPO}">GitHub</a></nav>
</header>
<main>
<section class="hero">
<div>
<h1>{t["h1"]}</h1>
<p class="sub">{t["sub"]}</p>
<p class="ctas"><a class="btn" href="#setup">{t["go"]}</a><a class="btn quiet" href="{REPO}">{t["code"]}</a></p>
</div>
<figure class="call" id="call">
<figcaption><span>{t["card"]}</span><time id="clock">0:00</time></figcaption>
<ol>
{lines}
</ol>
<button type="button" id="play" data-play="{t["play"]}" data-stop="{t["stop"]}"><i><svg viewBox="0 0 24 24" aria-hidden="true">{HANDSET}</svg></i><span>{t["play"]}</span></button>
<audio id="audio" preload="none" src="{p}call-{l}.mp3"></audio>
</figure>
<p class="cardnote">{t["cardnote"]}</p>
</section>

<section id="setup" class="setup">
<h2>{t["setup"]}</h2>
<p class="lead">{t["setuplead"]}</p>
<div class="ways">
<div class="way main">
<h3>{t["s1"]}</h3>
<div class="code"><pre><code>{e(ASK)}</code></pre><button type="button" class="copy" data-done="{t["copied"]}">{t["copy"]}</button></div>
<p>{t["s1p"]}</p>
<p class="small">{t["s1n"]}</p>
</div>
<div class="way">
<h3>{t["s2"]}</h3>
<div class="code"><pre><code>{e(CLONE)}</code></pre><button type="button" class="copy" data-done="{t["copied"]}">{t["copy"]}</button></div>
<p>{t["s2p"]}</p>
</div>
</div>
<h3 class="needh">{t["need"]}</h3>
<dl class="needs">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in t["needs"])}</dl>
<p class="wish">{t["wish"]} <a href="{WISH}">{t["wishgo"]}</a>.</p>
</section>

<section>
<h2>{t["can"]}</h2>
<dl class="cans">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in t["cans"])}</dl>
</section>

<section>
<h2>{t["safe"]}</h2>
<div class="rules">{"".join(f'<div class="r{i}"><h3>{t["col"][i]}</h3><ul>{"".join(f"<li>{x}</li>" for x in r)}</ul></div>' for i, r in enumerate(t["rules"]))}</div>
<p class="lead">{t["safep"]}</p>
</section>

<section class="faq">
<h2>{t["faq"]}</h2>
{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in t["faqs"])}
</section>
{give}</main>
<footer>
<p>{t["foot"]}</p>
<p><a href="{DISCORD}">Discord</a><a href="{REPO}">{t["src"]}</a><a href="{REPO}/blob/main/LICENSE">{t["lic"]}</a></p>
</footer>
<script src="{p}site.js" defer></script>
</body>
</html>
"""


(SITE / "de").mkdir(exist_ok=True)
(SITE / "index.html").write_text(page("en"), encoding="utf-8", newline="\n")
(SITE / "de/index.html").write_text(page("de"), encoding="utf-8", newline="\n")
