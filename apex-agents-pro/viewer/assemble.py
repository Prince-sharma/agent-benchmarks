#!/usr/bin/env python3
"""Join src/{style.css,explainer.html,app.js} into index.html (keeps the page a single static file)."""
from pathlib import Path
H = Path(__file__).resolve().parent; S = H / "src"
r = lambda n: (S / n).read_text()
(H / "index.html").write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="light">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>APEX-Agents-Pro explorer</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3 1h7l3 3v11H3z' fill='%232b6cb8'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<style>
{r('style.css')}
</style>
</head>
<body>
<header class="top">
  <div class="brand"><a href="#/">APEX-Agents-Pro explorer</a></div>
  <nav id="nav"><a href="#/" data-r="">Worlds</a><a href="#/requests" data-r="requests">All requests</a><a href="#/how" data-r="how">How it works</a><a href="#/results" data-r="results">Our results</a><a href="#/video" data-r="video">Video</a></nav>
  <span id="hdrstat" hidden></span>
</header>
<div id="app"><div class="wrap"><p class="soft">Loading…</p></div></div>
<template id="tpl-explainer">
{r('explainer.html')}
</template>
<script>
{r('world.js')}
{r('app.js')}
</script>
</body>
</html>
""")
print("wrote", H / "index.html")
