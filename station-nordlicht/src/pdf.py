import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        await pg.goto('file://./print.html'); await pg.wait_for_timeout(500)
        await pg.pdf(path='Druckmaterial_Station_Nordlicht.pdf', prefer_css_page_size=True, print_background=True)
        await b.close()
asyncio.run(main())
