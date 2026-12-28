# Aakwanambwa implementation plan (carried out in one session, task by task)

- [x] 1. Generation list + A4 PDF in Aakwanaamba, Aatundu, Okalyashanu: `generationIds(g)`, `openGeneration(g)`, `createPdf(o)` in
      app.js; `renderGeneration` in print.js. Checks: count equals the bar; first ancestor; a generation over several pages;
      phone width; signed out; high contrast. Deploy all three.
- [x] 2. Artwork: `scripts/make_logo.py` cuts the dog from the logo; writes `docs/icons/*`, `docs/img/*`.
- [x] 3. Brand: every name, colour, URL and text; check: nothing of the elephant or another app's configuration is left.
- [x] 4. Tree: `dogFor(id)`; mahangu branches; paw prints; homestead and cattle.
- [x] 5. Opening animation: phone, desktop, reduced motion, high contrast.
- [x] 6. Print theme, picture card, manifest, service worker.
- [x] 7. Local run with mock Firebase and invented relatives: no console errors.
- [x] 8. Firebase project, Firestore, seed (28 people, two overall admins), real rules back; GitHub repository and Pages.
- [x] 9. Screenshots, guides, cards, QR codes, WhatsApp messages.
- [x] 10. Android app, assetlinks.
- [x] 11. Photo gateway.
- [x] 12. Kokoro narration and three video adverts.

## Change on 28 December 2026 (after the first version)

The family asked for no mahangu in the design, only in the logo, and for cows that do not dominate. So:

- Branches are sandy trails with paw prints; a golden paw shines behind every relative at the tip of the tree.
- Under the oldest ancestor: kennels, two grown dogs, three puppies, a bowl and bones. One small cow far behind.
- Opening: the dog runs in, its family trots past; two small cows on the horizon.
- Texture: paw prints and bones. Tapping a relative throws little bones.
- Films: the pack on the path, a tree of golden paws, kennels; two small cows far away; narration without mahangu.
