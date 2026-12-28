# Aakwanambwa Family Tree

The family tree and family network of the Aakwanambwa, the clan of the dog: faithful, hard-working people of mahangu and cattle. Every relative is a dog with their own coat, ears and markings, in a tree of mahangu stalks that grows upward from the homestead of the oldest known ancestor at sunrise. The app also has member profiles and skills, chat, events and volunteering. It runs on Firebase and installs on Android, iPhone, iPad and computers.

- **Open the app:** https://aakwanambwa-family-tree.web.app
- **Guides & Android app (download page):** https://aakwanambwa-family-tree.web.app/guide/
- GitHub Pages mirror: https://fmsabisai.github.io/aakwanambwa-family-tree/

## Downloads

| What | File |
|---|---|
| 📱 **Android app (APK)** | [aakwanambwa-family-tree.apk](https://fmsabisai.github.io/aakwanambwa-family-tree/downloads/aakwanambwa-family-tree.apk) |
| 🎬 **Video adverts for WhatsApp** (3 films) | [Watch and download](https://fmsabisai.github.io/aakwanambwa-family-tree/guide/videos.html) |
| Quick start (PDF) | [01-Quick-Start.pdf](docs/guide/01-Quick-Start.pdf) |
| Complete user guide (PDF) | [02-Complete-User-Guide.pdf](docs/guide/02-Complete-User-Guide.pdf) |
| Sign in without Google (PDF) | [03-Sign-in-without-Google.pdf](docs/guide/03-Sign-in-without-Google.pdf) |
| Helping relatives (PDF) | [04-Helping-Relatives.pdf](docs/guide/04-Helping-Relatives.pdf) |
| Installing the app (PDF) | [05-Installing-the-App.pdf](docs/guide/05-Installing-the-App.pdf) |
| Admin and Onkungulu Yezimo (PDF) | [06-Admin-and-Onkungulu-Yezimo.pdf](docs/guide/06-Admin-and-Onkungulu-Yezimo.pdf) |
| WhatsApp messages | [whatsapp.html](https://aakwanambwa-family-tree.web.app/guide/whatsapp.html) · [.md](docs/guide/WhatsApp-messages.md) · [.txt](docs/guide/WhatsApp-messages.txt) |
| Picture cards | [card 1](docs/guide/card-1-what-is-aakwanambwa.png) · [card 2](docs/guide/card-2-family-helping-family.png) · [card 3](docs/guide/card-3-how-to-join.png) |
| QR codes | [QR card](docs/guide/aakwanambwa-qr-card.png) · [app QR](docs/guide/aakwanambwa-qr.png) · [Android QR](docs/guide/aakwanambwa-android-qr.png) |

## Features

- **Family tree** drawn with D3: pan, pinch and zoom; tap a dog to open that person and fold out their children; plus an Outline view.
- **One generation at a time:** tap a bar in *People per generation* to list everyone in it with how they are related, and print the list on A4.
- **Print to PDF:** the whole tree, one branch or one generation.
- **Generations are not fixed.** The admin or an Onkungulu Yezimo can tap *Add an earlier generation* on the oldest person, and the new ancestor becomes the root. Every generation number below moves up by one.
- **Roles:**
  - The admin.
  - *Onkungulu Yezimo*, trusted family-knowledge keepers who may edit the whole tree. The admin can rename this role in **Admin → Settings**.
  - Helpers, who look after relatives without phones.
  - Verified members.
- **Sign-in:** with Google, or without Google ("device" sign-in that the admin approves).
- **Profiles:** skills, work and businesses, with People search and family statistics.
- **Community:** chat with online presence, family events with volunteer tasks and calendar invitations, family news to the admin, and an activity log.
- **Accessibility:** larger text, high contrast and reduced motion.

## Project layout

| Path | What |
|---|---|
| `docs/` | The web app (served by Firebase Hosting and GitHub Pages) |
| `docs/js/app.js` | The whole app |
| `docs/js/firebase-config.js` | Firebase web config and the photo gateway URL |
| `docs/css/app.css` | The dog clan theme (midnight navy, sunset, mahangu gold) and the opening scene |
| `docs/icons/`, `docs/img/` | App icons, the dog in layers for the opening scene, the mahangu stalk, the logo and the woven-basket texture |
| `firestore.rules` | Security rules |
| `apps-script/Code.gs` | Photo gateway (Google Apps Script to a private Drive folder) |
| `scripts/make_logo.py` | Makes all icons and layers from the family logo |
| `guide/shots.py`, `guide/mock/` | Runs the app with an invented family: checks for errors and takes the guide screenshots |
| `scripts/seed.js` | One-off import of the family file (not committed) |
| `guide/build.py` | Builds the PDFs, cards, QR codes, WhatsApp messages and the download page. Screenshots in `guide/img` use a made-up example family. |

## Deploying

```
firebase deploy --only hosting,firestore --project aakwanambwa-family-tree
git push            # GitHub Pages serves /docs from main
```

The Android app is a Trusted Web Activity built with Bubblewrap; package `app.web.aakwanambwa_family_tree.twa`. The signing key is kept outside this repository, and `docs/.well-known/assetlinks.json` holds its SHA-256 fingerprint. The APK is served from GitHub Pages, because Firebase Hosting on the free plan does not allow executables.

## Photos

Photos go through the Apps Script gateway into a private Google Drive folder. The script checks who is asking before every upload, view and removal. `PHOTO_API` in `docs/js/firebase-config.js` holds its address; after editing `apps-script/Code.gs`, publish it as a new version of the same deployment so the address stays the same.
