"""Render every slide of a bundled deck to PNG at 1920x1080.
usage: python3 shots.py deck.html outdir [n1,n2,...]"""
import sys, asyncio, os
from playwright.async_api import async_playwright

async def main(path, out, only):
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
        await pg.goto('file://' + os.path.abspath(path))
        await pg.wait_for_timeout(4000)
        n = await pg.evaluate("document.querySelector('deck-stage') ? document.querySelectorAll('deck-stage > section').length : 0")
        if not n:
            n = await pg.evaluate("document.querySelectorAll('section').length")
        await pg.evaluate("document.getElementById('play-deck') && (document.getElementById('play-deck').style.display='none'); window.postMessage({__omelette_presenting:true},'*')")
        await pg.wait_for_timeout(500)
        for i in range(1, n + 1):
            if not only or i in only:
                await pg.wait_for_timeout(700)
                await pg.screenshot(path=f'{out}/slide-{i:02d}.png')
            await pg.keyboard.press('ArrowRight')
        print('slides', n)
        await b.close()

only = set(int(x) for x in sys.argv[3].split(',')) if len(sys.argv) > 3 else None
asyncio.run(main(sys.argv[1], sys.argv[2], only))
