# Aakwanambwa Family Tree: design (approved 2026-12-28)

> The mahangu and cattle parts of this design were replaced by dog families on 28 December 2026; see the end of the plan.

**Intent.** The fourth family app, for the Aakwanambwa, the clan of the dog: loyal, hard-working mahangu and cattle farmers.
Everything the Okalyashanu, Aatundu and Aakwanaamba apps have, with its own theme.

**Approaches considered.** (1) *Chosen:* copy the Aakwanaamba app (the newest) and replace the theme. (2) Start fresh: risks
losing features. (3) One shared codebase for all apps: puts three live apps at risk.

**Design**
- Colours from the family logo: midnight navy, sunset orange, deep red, mahangu gold, cream.
- Opening: dawn over a mahangu field; cattle walk out in a line; the dog runs in, sits and lifts its head; the mahangu
  ripens and the name appears.
- Tree: branches are mahangu stalks growing from a homestead, cattle graze below. Each relative is a dog with their own coat,
  ears and markings; elders grey, the youngest are puppies. Opening someone leaves a trail of paw prints.
- Same materials as the other apps: icons, 6 PDF guides, picture cards, QR codes, WhatsApp messages, print to PDF, Android
  app, photo gateway, three video adverts. Narration: Kokoro `bm_george`, speed 0.9, as for Aakwanaamba.
- Own Firebase project and public GitHub repository, both `aakwanambwa-family-tree`.

**New in all four apps: people of one generation.** Tapping a bar in "People per generation" opens a list of everyone in that
generation, grouped by parent, with the line of descent. It prints as an A4 PDF. The same print is offered at the bottom of the
tree and in the print window.

**Constraints**
- `source/`, seed data, the admin's email and signing keys never enter the repository.
- The dog photo is a drawing reference only (licence unknown). Guides and films use invented relatives.
- Reduced motion and high contrast keep working.
