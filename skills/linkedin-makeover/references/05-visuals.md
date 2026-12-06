# Phase 5: Banner and photo

Banner spec: **1584 × 396 px**, PNG or JPG, under 8 MB. Export at 2× (3168 × 792) so it stays sharp; LinkedIn downsizes.

## Pick the tool, in this order

1. **An image tool the person already has connected** (ChatGPT or Gemini images, Midjourney, Ideogram, Firefly, Higgsfield…). Check what it can actually do first: some connectors only browse past generations or check balance and can't generate. If so, say so and fall back. AI image tools are good for illustrations and backgrounds, but poor at exact text and logos. Generate the art there, then composite text and logos with option 2.
2. **HTML template + headless browser:** copy `templates/banner.html` into the working folder, replace every `{{…}}` placeholder, then run `scripts/render_banner.py banner.html --out banner.png`. Best control over type, brand colours and logos. Needs Chrome, Chromium or Edge, or Playwright.
3. **Pillow:** `render_banner.py --spec banner.json` (example spec in the script's help). No browser needed. Plainer, but clean. It shrinks the headline to fit and warns if it's too long.
4. **Canva brief:** the script prints one if nothing else works. The person builds it in Canva's "LinkedIn Background Photo" template.

## Brand inputs

Ask for (or find on their website / brand repo): logo/wordmark, 1-3 colours, fonts, any illustrations or mascots, client logos they're allowed to show. Use the **lightest tint** of the brand colour as the background; dark banners fight the photo and the page.

## Layout rules (learned the hard way)

- **The profile photo covers the bottom-left.** Roughly the left 30% and bottom 60%, and it sits higher than you'd expect. Render with `--guides` and keep everything important out of the red zone. After the person uploads, look at a screenshot of the real profile and adjust.
- **Mobile crops the sides and shrinks everything.** Keep the headline ≥ 44 px and inside the middle.
- **One idea.** ≤ 12 words. Playful is fine and memorable. The headline under the banner does the keyword work.
- **Don't repeat name and title.** LinkedIn prints them directly below.
- **Proof, not pitch:** 2-3 award or credential chips, and/or a "Trusted by" logo row.
- **Logos:** same visual height, centred in equal-width columns, one colour treatment (all mono or all colour). If they want many, two rows is fine. Don't silently drop logos between versions; keep a list and check each render against it.
- **Fill dead space deliberately:** wordmark or a small brand element above the photo area, if it helps. Not clutter.

## Iteration loop

1. Render 3-4 genuinely different directions (e.g. no logos/playful, logo row, logo wall, illustration-led).
2. Look at each render yourself before showing it (open the PNG). Check text clipping, photo zone, logo alignment.
3. Show them side by side with a recommendation.
4. Refine the chosen one in small steps. Re-render with guides each time.
5. Hand over the final PNG. **They upload it** (Edit intro → camera icon on the banner), unless your browser tool can genuinely upload files.
6. Ask for, or take, a screenshot of the live profile and do one last check against the real photo position.

## Photo

Recommend; don't upload. Good: recent, face fills most of the circle, eye level, soft light, plain or brand-tint background, a real smile. Avoid: group crops, sunglasses, logos, heavy filters. A 400 × 400 px minimum; square.
