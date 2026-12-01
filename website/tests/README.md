# Browser responsive check

Build and start the website first. With Node 22 or newer and an installed Chrome/Chromium, set `CHROME_PATH` to its executable and run:

```powershell
$env:CHROME_PATH = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
node tests/responsive.browser.mjs http://127.0.0.1:3317
```

The check uses Node built-ins and Chrome's debugging protocol with its own temporary profile. It visits the landing page, playground, About and Privacy at 360, 390, 768, 1024 and 1280 pixels. It checks document overflow, visible standalone control/link targets, table-heading contrast and the fixed illustrated Upstream's contents. Inline prose links are excluded from the standalone-target check. It exits nonzero on failure and removes only its own profile.

This browser check is opt-in and is separate from `npm test`; no browser package is installed. It does not submit text, measure accessibility comprehensively, establish layout-shift scores or replace keyboard/reduced-motion and physical-phone checks.
