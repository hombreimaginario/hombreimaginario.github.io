"""Páginas del generador de discos de Tiger Road (Saturn y Dreamcast). El motor (engine.js, tr-music.wasm) y los datos de las
plantillas están en build/tiger-road/ y salen de los repositorios de los ports (make builder-template); aquí solo el HTML,
con la cabecera de la web. Se llama desde tools/build.py."""
import hashlib
import html
import pathlib

CSS = """
<style>
.bld { display:flex; flex-direction:column; gap:32px; }
.bld-hero { display:grid; grid-template-columns:1fr; gap:20px; }
.bld-hero img { width:100%; height:auto; border:1px solid var(--line); }
.bld-hero img.pixel { image-rendering:pixelated; }
.fmts { display:flex; flex-direction:column; gap:8px; }
.fmts label { display:flex; gap:10px; align-items:baseline; font-size:15px; cursor:pointer; }
.bld h1 { font-size:28px; line-height:1.2; margin:0; color:var(--ink); font-weight:600; }
.bld .kicker { font-family:var(--mono); font-size:13px; color:var(--muted); margin:0 0 6px; }
.bld p { margin:0; color:var(--text); }
.bld .lead { font-size:17px; }
.step { background:var(--surface); border:1px solid var(--line); padding:20px; display:flex; flex-direction:column; gap:14px; }
.step h2 { font-size:15px; margin:0; font-family:var(--mono); font-weight:500; color:var(--ink); display:flex; gap:10px; align-items:baseline; }
.step h2 .n { color:var(--accent); }
.step.off { opacity:.5; }
.drop { border:1.5px dashed var(--chip); padding:22px; text-align:center; font-size:15px; color:var(--soft); display:block; cursor:pointer; }
.drop.over { border-color:var(--accent); background:#EEF2FD; }
.drop b { color:var(--accent); font-weight:500; }
.drop .names { display:block; font-family:var(--mono); font-size:12px; color:var(--muted); margin-top:6px; word-break:break-all; }
.drop input { position:absolute; width:1px; height:1px; opacity:0; }
.files { list-style:none; margin:0; padding:0; font-family:var(--mono); font-size:13px; display:flex; flex-direction:column; gap:6px; }
.files li { display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; padding:8px 10px; background:var(--bg); }
.ok { color:#1F7A3A; } .opt { color:var(--muted); } .bad { color:#B3261E; }
.btn { align-self:flex-start; font:500 15px var(--sans); background:var(--accent); color:#fff; border:0; padding:10px 18px; cursor:pointer; }
.btn[disabled] { background:var(--chip); color:var(--muted); cursor:default; }
.note { font-size:14px; color:var(--soft); background:var(--code-bg); padding:10px 12px; }
.msg { color:#B3261E; font-size:14px; }
.msg:empty { display:none; }
.bar { height:8px; background:var(--code-bg); }
.bar span { display:block; height:100%; width:0; background:var(--accent); transition:width .3s; }
.stages { list-style:none; margin:0; padding:0; font-family:var(--mono); font-size:13px; display:flex; flex-direction:column; gap:4px; color:var(--muted); }
.stages li::before { content:'· '; }
.stages .done { color:var(--text); } .stages .done::before { content:'✓ '; }
.stages .now { color:var(--accent); } .stages .now::before { content:'› '; }
.dl a { display:inline-block; font:500 15px var(--sans); background:#1F7A3A; color:#fff; padding:10px 18px; text-decoration:none; }
.run, .dl { display:flex; flex-direction:column; gap:12px; }
.run[hidden], .dl[hidden] { display:none; }
.faq { display:flex; flex-direction:column; gap:14px; font-size:15px; }
.faq h3 { font-size:15px; margin:0 0 4px; color:var(--ink); }
@media (min-width:720px) { .bld-hero { grid-template-columns:1fr 1fr; align-items:center; } }
</style>
"""

CFG = {
    'ss': dict(console='Saturn', img='/img/2026/tiger-road-ss-bezel2.png', w=320, h=224,
               alt='Tiger Road on the Saturn with an illustrated bezel on the side bands.',
               fmt='<b>BIN/CUE</b>: for Saroo, Fenrir and other optical drive emulators, or to burn to a CD-R.',
               stages=['Checking your ROM files', 'Building the program, graphics and voices', 'Generating music tracks', 'Writing the disc image'],
               after='A .zip with the .cue, the data track and the 34 audio tracks.',
               play='A Saturn with a Saroo, a Fenrir or another drive emulator, or a modded console that runs CD-Rs. It also works in Mednafen.',
               credits='The bezel artwork is by Capcom, taken from the Capcom wiki.'),
    'dc': dict(console='Dreamcast', img='/img/2026/tiger-road-dc-cover-art.jpg', w=720, h=720,
               alt='Tiger Road cover art for the Dreamcast: a tiger and a dragon face each other behind the hero and three warriors with their weapons, under the Tiger Road logo.',
               fmt='<b>GDI</b>: comes as a folder ready to copy to your GDEMU SD card, and also plays in Flycast.',
               stages=['Checking your ROM files', 'Building the program and the texts', 'Generating music tracks', 'Writing the disc image'],
               after='A .zip with the folder for your GDEMU SD card: disc.gdi and its tracks.',
               play='A Dreamcast with a GDEMU or another drive emulator that loads GDI images, or Flycast. It can\'t be burned to a CD-R.',
               credits='The cover shown in the GDEMU menu uses artwork by Capcom, taken from the Capcom wiki.'),
    'ng': dict(console='Neo Geo', thing='ROM', sets='arcade sets', jp='Japanese text and logo', img='/img/2026/tiger-road-ng-level2-standing.png', w=256, h=224, pixel=True, kicker='ROM builder',
               h1='Build your own Tiger Road ROM for the Neo Geo', what='the Neo Geo cartridge ROM',
               alt='Tiger Road on the Neo Geo: the hero ducks behind a pillar in a two-storey purple hall while guards close in.',
               fmt=('<p>Choose the one for your flash cart or emulator:</p><div class="fmts">'
                    '<label><input type="radio" name="format" value="neo" checked> <span><b>.neo</b>: NeoSD, MiSTer and emulators that read .neo files.</span></label>'
                    '<label><input type="radio" name="format" value="darksoft"> <span><b>Darksoft</b>: a folder to copy to the SD card.</span></label>'
                    '<label><input type="radio" name="format" value="backbit"> <span><b>BackBit</b>: a folder to copy to the SD card of the BackBit Platinum.</span></label></div>'),
               note=("Part of the cartridge music is played from recordings, because the Neo Geo's sound chip has four FM channels and the arcade "
                     "uses six. Those recordings can't be shared either, so your browser makes them by emulating the arcade's sound chips. "
                     "It takes a minute or less on a recent computer: be patient and keep this tab open."),
               btn='Build ROM', stages=['Checking your ROM files', 'Building the program and the graphics', 'Recording the music parts', 'Writing the files'],
               after='A .zip with the ROM in the format you chose.',
               play='A Neo Geo MVS or AES with a NeoSD, Darksoft or BackBit flash cart, or the Neo Geo core of MiSTer. The settings are in the BIOS soft DIP menu on the MVS and in the options menu after the title screen on the AES.',
               mem='The ROM takes a few hundred MB of memory while it\'s being built.',
               credits='The bezel artwork is by Capcom, taken from the Capcom wiki.'),
    'ngcd': dict(console='Neo Geo CD', jp='Japanese text and logo', img='/img/2026/tiger-road-ng-level2-standing.png', w=256, h=224, pixel=True,
               alt='Tiger Road on the Neo Geo CD: the hero ducks behind a pillar in a two-storey purple hall while guards close in.',
               fmt=('<b>ISO + WAV with a CUE file</b>: for the Neo CD SD Loader, for burning a CD-R, and for emulators that load CUE files. '
                    'Two CUE files are included: the normal one, with the 2-second gaps between audio tracks that a burned disc needs, and one without them '
                    'for the SD Loader or for converting to CHD (MAME).'),
               note=("The music on the disc is played from CD audio tracks in a new stereo mix. They can't be shared either, so your browser recreates them by "
                     "emulating the arcade's two YM2203 sound chips, channel by channel. This is the slow part: it takes about four or five minutes on a recent "
                     "computer. Be patient and keep this tab open."),
               stages=['Checking your ROM files', 'Building the program and the graphics', 'Generating music tracks', 'Writing the disc image'],
               after='A .zip with the ISO, the 32 music tracks as WAV files and the two CUE files.',
               play='A Neo Geo CD (or CDZ) with the Neo CD SD Loader, or a modded console that runs CD-Rs. It also works in emulators that load CUE files with WAV tracks; for MAME, convert it to CHD with chdman using the CUE file without gaps.',
               credits='The bezel artwork is by Capcom, taken from the Capcom wiki.'),
}


def _top(root):
    src = (root / 'projects/tiger-road/index.html').read_text()
    return src[:src.index('</header>') + len('</header>')].replace('aria-current="page"', '')


def page(top, k, c, ver):
    stages = ''.join(f'<li><span class="t">{html.escape(s)}</span></li>' for s in c['stages'])
    body = f'''
<main id="main" class="bld" data-builder="{k}" data-base="/build/tiger-road/">
<a class="back" href="/projects/tiger-road/">← Tiger Road</a>
<div class="bld-hero">
<div>
<p class="kicker">{c.get("kicker", "disc builder")} · V1.2</p>
<h1>{c.get("h1", f'Build your own Tiger Road disc for the {c["console"]}')}</h1>
</div>
<img{' class="pixel"' if c.get("pixel") else ""} src="{c["img"]}" alt="{c["alt"]}" width="{c["w"]}" height="{c["h"]}">
</div>
<p class="lead">I can't share Capcom's ROMs, so there's no {c.get("thing", "disc")} to download. This page builds {c.get("what", f'the {c["console"]} disc image')} from the {c.get("sets", "arcade ROM sets")} you own. Everything happens in your browser: your files are never uploaded anywhere.</p>
<section class="step">
<h2><span class="n">1</span> Add your arcade ROMs</h2>
<p>Both MAME ROM sets are needed, as .zip files: split (two files) or merged (toramich inside tigeroad.zip). Every file is checked against its expected checksum.</p>
<label class="drop">Drop your ROM files here or <b>choose files</b><input id="roms" type="file" accept=".zip" multiple><span class="names"></span></label>
<ul class="files">
<li data-set="us"><span>tigeroad.zip <span class="opt">· Tiger Road, World/US</span></span><span class="st opt">required</span></li>
<li data-set="jp"><span>toramich.zip <span class="opt">· Tora-he no Michi, Japan: {c.get("jp", "Japanese text, logo and voices")}</span></span><span class="st opt">required</span></li>
</ul>
<p class="msg"></p>
</section>
<section class="step later off">
<h2><span class="n">2</span> Format</h2>
{c["fmt"] if c["fmt"].startswith("<") and not c["fmt"].startswith("<b>") else f'<p>{c["fmt"]}</p>'}
</section>
<section class="step later off">
<h2><span class="n">3</span> Build</h2>
<p class="note">{c.get("note", "The music on the disc is played from CD audio tracks. They can't be shared either, so your browser recreates them by emulating the arcade's two YM2203 sound chips, channel by channel, and mixing them in stereo. This takes two or three minutes on a recent computer: keep this tab open.")}</p>
<button class="btn" id="build" disabled data-label="{c.get("btn", "Build disc image")}">{c.get("btn", "Build disc image")}</button>
<div class="run" hidden><div class="bar"><span></span></div><ul class="stages">{stages}</ul></div>
<div class="dl" hidden><a href="#">Download</a><p class="note">{c["after"]}</p></div>
</section>
<section class="faq">
<h3 style="font-size:17px">Questions</h3>
<div><h3>Where do I get the ROMs?</h3><p>From your own arcade board or a set you legally own. I can't help with that.</p></div>
<div><h3>What do I need to play it?</h3><p>{c["play"]}</p></div>
<div><h3>Which browsers work?</h3><p>Recent versions of Chrome, Edge, Firefox and Safari on a computer. {c.get("mem", "The disc takes a few hundred MB of memory while it's being built.")}</p></div>
<div><h3>Credits</h3><p>{c["credits"]}</p></div>
<div><h3>Something went wrong</h3><p>If a file isn't found, it's probably from another version of the game or a different MAME set. Tell me on <a href="https://x.com/hombreimagina">X</a> which one you have.</p></div>
</section>
</main>
<script type="module" src="/build/tiger-road/{"page-ng.js" if k in ("ng", "ngcd") else "page.js"}?v={ver}"></script>
</div>
</body>
</html>
'''
    t = top.replace('<title>Tiger Road · hombreimaginario</title>', f'<title>{c.get("kicker", "disc builder").capitalize()} · Tiger Road {c["console"]} · hombreimaginario</title>')
    t = t.replace('https://hombreimaginario.com/projects/tiger-road/', f'https://hombreimaginario.com/build/tiger-road-{k}/')
    return t.replace('</head>', CSS + '</head>') + body


def _top_sw(root):
    src = (root / 'projects/shadow-warrior/index.html').read_text()
    return src[:src.index('</header>') + len('</header>')].replace('aria-current="page"', '')


def page_sw(top, ver):
    files = [('SW.GRP', 'Shadow Warrior'), ('WT.GRP', 'Wanton Destruction'),
             ('dragon', 'the dragon folder: Twin Dragon'), ('music', 'the MUSIC folder: Track02.ogg to Track14.ogg')]
    lis = ''.join(f'<li data-f="{k}"><span>{k if k not in ("dragon", "music") else k + "/"} <span class="opt">· {html.escape(d)}</span></span><span class="st opt">required</span></li>' for k, d in files)
    stages = ''.join(f'<li><span class="t">{s}</span></li>' for s in ['Finding your game files', 'Converting the music', 'Building the menus and start screens', 'Writing the disc image'])
    body = f'''
<main id="main" class="bld" data-builder="sw" data-base="/build/shadow-warrior/">
<a class="back" href="/projects/shadow-warrior/">← Shadow Warrior</a>
<div class="bld-hero">
<div>
<p class="kicker">disc builder · v1.0</p>
<h1>Build your own Shadow Warrior: 30th Anniversary Edition disc for the Dreamcast</h1>
</div>
<img src="/img/2026/shadow-warrior-dc-cover-art.jpg" alt="Shadow Warrior cover art: Lo Wang in a red and black illustration." width="720" height="720">
</div>
<p class="lead">I can't share the game's data, so there's no disc to download. This page builds the Dreamcast disc from your own copy of Shadow Warrior Classic Complete from GOG. Everything happens in your browser: your files are never uploaded anywhere.</p>
<p class="lead">This is a non-commercial port based on the source code released by 3D Realms under the GNU General Public License.</p>
<section class="step">
<h2><span class="n">1</span> Choose your game folder</h2>
<p>Pick the folder where GOG installed Shadow Warrior Classic Complete, or drop it here. The page looks for these files inside it:</p>
<label class="drop">Drop your game folder here or <b>choose a folder</b><input id="game" type="file" webkitdirectory multiple><span class="names"></span></label>
<ul class="files">{lis}</ul>
<p class="note">If you have another version of the game (Steam, for example), tell me on <a href="https://x.com/hombreimagina">X</a> and I'll look into supporting it.</p>
<p class="msg"></p>
</section>
<section class="step later off">
<h2><span class="n">2</span> Format</h2>
<p><b>CDI</b>: for GDEMU, MODE and other drive emulators, or to burn to a CD-R on consoles that can read them. It also plays in Flycast.</p>
</section>
<section class="step later off">
<h2><span class="n">3</span> Build</h2>
<p class="note">Your browser converts the soundtrack to the Dreamcast's sound format and writes a 740 MB disc image. It takes a few minutes and needs quite a lot of memory: be patient and keep this tab open.</p>
<button class="btn" id="build" disabled data-label="Build disc image">Build disc image</button>
<div class="run" hidden><div class="bar"><span></span></div><ul class="stages">{stages}</ul></div>
<div class="dl" hidden><a href="#">Download</a><p class="note">A .zip with the CDI.</p></div>
</section>
<section class="faq">
<h3 style="font-size:17px">Questions</h3>
<div><h3>Where do I get the game?</h3><p>Shadow Warrior Classic Complete is sold on GOG. It includes the original game and both expansions.</p></div>
<div><h3>What do I need to play it?</h3><p>A Dreamcast with GDEMU, MODE or another drive emulator, or a console that reads CD-Rs. It also works in Flycast.</p></div>
<div><h3>Which browsers work?</h3><p>Recent versions of Chrome, Edge, Firefox and Safari on a computer. The disc takes one or two GB of memory while it's being built.</p></div>
<div><h3>Credits</h3><p>The illustrations shown on the start-up screens and the GDEMU cover are from the Shadow Warrior wiki.</p></div>
<div><h3>Something went wrong</h3><p>If a file isn't found or doesn't match, it's probably from another version of the game. Tell me on <a href="https://x.com/hombreimagina">X</a> which one you have.</p></div>
</section>
</main>
<script type="module" src="/build/shadow-warrior/page.js?v={ver}"></script>
</div>
</body>
</html>
'''
    t = top.replace('<title>Shadow Warrior: 30th Anniversary Edition · hombreimaginario</title>', '<title>Disc builder · Shadow Warrior DC · hombreimaginario</title>')
    t = t.replace('https://hombreimaginario.com/projects/shadow-warrior/', 'https://hombreimaginario.com/build/shadow-warrior-dc/')
    return t.replace('</head>', CSS + '</head>') + body


def _top_cru(root):
    src = (root / 'projects/cruisn-usa/index.html').read_text()
    return src[:src.index('</header>') + len('</header>')].replace('aria-current="page"', '')


def page_cru(top, ver):
    stages = ''.join(f'<li><span class="t">{s}</span></li>' for s in ['Checking your ROM files', 'Downloading the disc template', 'Writing the disc image'])
    body = f'''
<main id="main" class="bld" data-builder="cru" data-base="/build/cruisn-usa/">
<a class="back" href="/projects/cruisn-usa/">← Cruis'n USA: Arcade Edition</a>
<div class="bld-hero">
<div>
<p class="kicker">disc builder · V1.2</p>
<h1>Build your own Cruis'n USA: Arcade Edition disc for the Dreamcast</h1>
</div>
<img src="/img/2026/cruisn-usa-dc-cover-art.jpg" alt="Cruis'n USA: Arcade Edition cover art: a silver sports car and a red Ferrari race along a canyon road under the Cruis'n USA logo." width="720" height="720">
</div>
<p class="lead">I can't share Midway's ROMs, so there's no disc to download. This page builds the Dreamcast disc image from the arcade ROM set you own. Everything happens in your browser: your files are never uploaded anywhere.</p>
<p class="lead">This is a non-commercial port based on the source code of version 4.1 of the original arcade, and it is not licensed by or affiliated with Midway.</p>
<section class="step">
<h2><span class="n">1</span> Add your arcade ROMs</h2>
<p>The MAME ROM set of revision L4.1 is needed, as a .zip file. Every file is checked against its expected checksum.</p>
<label class="drop">Drop your ROM files here or <b>choose files</b><input id="roms" type="file" accept=".zip" multiple><span class="names"></span></label>
<ul class="files">
<li><span>crusnusa.zip <span class="opt">· Cruis'n USA, revision L4.1</span></span><span class="st opt">required</span></li>
</ul>
<p class="msg"></p>
</section>
<section class="step later off">
<h2><span class="n">2</span> Format</h2>
<p><b>CDI</b>: for GDEMU, MODE and other drive emulators, or to burn to a CD-R on consoles that can read them. It also plays in Flycast.</p>
</section>
<section class="step later off">
<h2><span class="n">3</span> Build</h2>
<p class="note">The game's program and sound are made from the arcade ROMs, so they can't be shared either. Your browser downloads them in a 60 MB template that only your ROM files can unlock, and writes a 740 MB disc image. It takes a minute or less, but needs quite a lot of memory: keep this tab open.</p>
<button class="btn" id="build" disabled data-label="Build disc image">Build disc image</button>
<div class="run" hidden><div class="bar"><span></span></div><ul class="stages">{stages}</ul></div>
<div class="dl" hidden><a href="#">Download</a><p class="note">A .zip with the CDI.</p></div>
</section>
<section class="faq">
<h3 style="font-size:17px">Questions</h3>
<div><h3>Where do I get the ROMs?</h3><p>From your own arcade board or a set you legally own. I can't help with that.</p></div>
<div><h3>What do I need to play it?</h3><p>A Dreamcast with GDEMU, MODE or another drive emulator, or a console that reads CD-Rs. It also works in Flycast.</p></div>
<div><h3>Which browsers work?</h3><p>Recent versions of Chrome, Edge, Firefox and Safari on a computer. The disc takes one or two GB of memory while it's being built.</p></div>
<div><h3>Credits</h3><p>The GDEMU cover is by <a href="https://x.com/zanac_dx">Zanac DX</a>.</p></div>
<div><h3>Something went wrong</h3><p>If a file isn't found, it's probably from another revision of the game or a different MAME set. Tell me on <a href="https://x.com/hombreimagina">X</a> which one you have.</p></div>
</section>
</main>
<script type="module" src="/build/cruisn-usa/page.js?v={ver}"></script>
</div>
</body>
</html>
'''
    t = top.replace('<title>Cruis&#x27;n USA: Arcade Edition · hombreimaginario</title>', '<title>Disc builder · Cruis&#x27;n USA DC · hombreimaginario</title>')
    t = t.replace('https://hombreimaginario.com/projects/cruisn-usa/', 'https://hombreimaginario.com/build/cruisn-usa-dc/')
    return t.replace('</head>', CSS + '</head>') + body


def main(root):
    top = _top(root)
    tr = root / 'build/tiger-road'
    vers = {js: hashlib.sha1((tr / f'page{js}.js').read_bytes() + (tr / f'engine{js}.js').read_bytes()).hexdigest()[:8] for js in ('', '-ng')}
    for k, c in CFG.items():
        ver = vers['-ng' if k in ('ng', 'ngcd') else '']
        d = root / 'build' / f'tiger-road-{k}'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(page(top, k, c, ver))
    if (root / 'build/shadow-warrior/page.js').exists():
        ver = hashlib.sha1((root / 'build/shadow-warrior/page.js').read_bytes() + (root / 'build/shadow-warrior/engine.js').read_bytes()).hexdigest()[:8]
        d = root / 'build' / 'shadow-warrior-dc'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(page_sw(_top_sw(root), ver))
    if (root / 'build/cruisn-usa/page.js').exists():
        ver = hashlib.sha1((root / 'build/cruisn-usa/page.js').read_bytes() + (root / 'build/cruisn-usa/engine.js').read_bytes()).hexdigest()[:8]
        d = root / 'build' / 'cruisn-usa-dc'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(page_cru(_top_cru(root), ver))
