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
<title>AutomationBench Explorer</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<style>
{r('style.css')}
</style>
</head>
<body>
<header class="top">
  <div class="brand">AutomationBench <span>Explorer</span></div>
  <nav id="nav"><a href="#/" data-r="">How it works</a><a href="#/tasks" data-r="tasks">30 tasks</a><a href="#/runs" data-r="runs">Our runs</a><a href="#/video" data-r="video">Video</a></nav>
  <div class="grow"></div><span class="small muted" id="hdrstat"></span>
</header>
<div id="app"><div class="wrap"><p class="muted">Loading…</p></div></div>
<template id="tpl-explainer">
{r('explainer.html')}
</template>
<script>
{r('app.js')}
</script>
</body>
</html>
""")
print("wrote", H / "index.html")
