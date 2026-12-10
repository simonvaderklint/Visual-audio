#!/usr/bin/env python3
"""Bygger feed.xml för podden "JOSEF – Bibeläventyr i rymden".

Kör från repots rot:  python3 josef/bygg_feed.py
Läser längd och filstorlek från mp3-filerna i josef/avsnitt/.
"""
import os
import subprocess
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

BAS = "https://simonvaderklint.github.io/Visual-audio/josef"
MAPP = os.path.dirname(os.path.abspath(__file__))

TITEL = "JOSEF – Bibeläventyr i rymden"
FORFATTARE = "Teodor Lindh & Simon Väderklint"
AGARE = "Simon Väderklint"
EPOST = "simon.vaderklint@gmail.com"

BESKRIVNING = """Välkommen till ”Bibeläventyr i rymden”, en spektakulär sci-fi-produktion som tar oss på en hisnande resa genom böckernas bok. Upplev berättelsen om Josef drömmaren som du aldrig hört den förut – fylld av spänning, humor och oväntade vändningar.

Följ med när Josef, en ung hebré med en extraordinär gåva att förutse framtiden i sina drömmar, dras in i en virvelvind av svartsjuka och intriger. Kommer hans fäders Gud att leda honom genom alla prövningar och mänskliga ambitioner? Kommer hans drömmar någonsin få se dagens ljus? Denna unika berättelse utforskar livets strider, förlåtelse och självupptäckt.

Res genom futuristiska städer, korsa tid och rum och möt en färgstark ensemble av karaktärer som kommer få dig att skratta och hålla dig fängslad från början till slut.

Denna episka ljuddramaproduktion är särskilt utformad för åldersgruppen 7-15 och tar dig med på en äventyrlig resa som inte lämnar någon oberörd. Missa inte chansen att uppleva denna unika kombination av sci-fi och biblisk berättelse – en ljudupplevelse du sent kommer att glömma."""

# Avsnitt 1 får äldst datum så att ordningen blir rätt överallt.
FORSTA_DATUM = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)

# Egna avsnittsbeskrivningar kan läggas in här, t.ex. {1: "Josef drömmer ..."}
AVSNITTSTEXT = {}


def langd(fil):
    s = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", fil], capture_output=True, text=True, check=True)
    sek = round(float(s.stdout.strip()))
    return f"{sek // 3600:02d}:{sek % 3600 // 60:02d}:{sek % 60:02d}"


def cdata(text):
    return "<![CDATA[" + text.replace("]]>", "]]]]><![CDATA[>") + "]]>"


avsnitt = []
for i in range(1, 11):
    namn = f"josef-avsnitt-{i:02d}.mp3"
    fil = os.path.join(MAPP, "avsnitt", namn)
    text = AVSNITTSTEXT.get(
        i, f"Del {i} av 10 i ljuddramat {TITEL}. Ett sci-fi-äventyr om Josef drömmaren för barn och unga 7–15 år.")
    avsnitt.append(f"""    <item>
      <title>{escape(f"Avsnitt {i}")}</title>
      <description>{cdata(text)}</description>
      <itunes:summary>{escape(text)}</itunes:summary>
      <enclosure url="{BAS}/avsnitt/{namn}" length="{os.path.getsize(fil)}" type="audio/mpeg"/>
      <guid isPermaLink="false">josef-bibelaventyr-i-rymden-avsnitt-{i:02d}</guid>
      <pubDate>{format_datetime(FORSTA_DATUM + timedelta(minutes=i))}</pubDate>
      <itunes:duration>{langd(fil)}</itunes:duration>
      <itunes:episode>{i}</itunes:episode>
      <itunes:season>1</itunes:season>
      <itunes:episodeType>full</itunes:episodeType>
      <itunes:explicit>false</itunes:explicit>
      <itunes:image href="{BAS}/omslag.jpg"/>
    </item>""")

feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
  xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
  xmlns:content="http://purl.org/rss/1.0/modules/content/"
  xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{escape(TITEL)}</title>
    <link>{BAS}/</link>
    <atom:link href="{BAS}/feed.xml" rel="self" type="application/rss+xml"/>
    <language>sv</language>
    <copyright>© 2023 {escape(FORFATTARE)}</copyright>
    <description>{cdata(BESKRIVNING)}</description>
    <itunes:summary>{escape(BESKRIVNING)}</itunes:summary>
    <itunes:author>{escape(FORFATTARE)}</itunes:author>
    <itunes:owner>
      <itunes:name>{escape(AGARE)}</itunes:name>
      <itunes:email>{EPOST}</itunes:email>
    </itunes:owner>
    <itunes:image href="{BAS}/omslag.jpg"/>
    <image>
      <url>{BAS}/omslag.jpg</url>
      <title>{escape(TITEL)}</title>
      <link>{BAS}/</link>
    </image>
    <itunes:category text="Kids &amp; Family">
      <itunes:category text="Stories for Kids"/>
    </itunes:category>
    <itunes:category text="Religion &amp; Spirituality">
      <itunes:category text="Christianity"/>
    </itunes:category>
    <itunes:explicit>false</itunes:explicit>
    <itunes:type>serial</itunes:type>
{chr(10).join(avsnitt)}
  </channel>
</rss>
"""

with open(os.path.join(MAPP, "feed.xml"), "w", encoding="utf-8") as f:
    f.write(feed)
print("feed.xml skriven")
