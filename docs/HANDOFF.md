# Handoff: Dent Lines

Where things stand, for whoever picks this up next (Derek, Claude in chat, or Claude Code).
Update it at the end of every working session. Newest notes at the top of each section.

## Current state (2026-12-02)

| Item | State |
|---|---|
| Local run | Works: `docker compose up --build -d` → http://localhost:8102 (landing page), http://localhost:8102/app/ (the board), `/health` ok. Blue "Local" banner on the landing page only. |
| GitHub repo + CI | `BridgeLaneLabs/dentlines` (public), CI green. GHCR image is public. |
| UAT (`uat-dentlines.bridgelanelabs.com`) | Running on `bll-prod-01` in `/opt/bll/dentlines-uat/` (`COMPOSE_PROJECT_NAME=dentlines-uat`, `IMAGE_TAG=uat`), own tunnel `dentlines-uat`, behind Cloudflare Access (Derek + Scott). Serves the **full** board. |
| Production | Not yet. `df7ff3f` is already tagged `:prod` (early promote), but no prod folder or `dentlines-prod` tunnel exists; `dentlines.bridgelanelabs.com` is still a route on the **bridgelanelabs-web-prod** tunnel (coming-soon page). |
| Alerts | None yet. |

## Next steps (in order)

1. Derek and Scott check UAT; Derek says "promote".
2. Promote to production for the approved commit (re-run if newer than `df7ff3f`).
3. Cloudflare: tunnel `dentlines-prod`; move the `dentlines.bridgelanelabs.com` route off bridgelanelabs-web-prod onto it (`http://web:8000`).
4. On `bll-prod-01`: `/opt/bll/dentlines/` (`COMPOSE_PROJECT_NAME=dentlines`, `IMAGE_TAG=prod`), steps in `docs/WORKFLOW.md`.
5. Then remove `dentlines` from `PLACEHOLDERS` in bridgelanelabs-web's `app/main.py`.

## Done 2026-12-02 (Derek's feedback)

- Landing page: how-to-use section removed (these become phone apps). About & support link in the nav and footer.
- `/about/`: "brought to you by Bridge Lane Labs", website, support email, Discord, and a thank-you to DDR.
- DDR homage: white parts of `docs/ddr_logo.jpg` as `site/app/ddr-mark.png`, tiny and ~16% opacity in the board's lower right (and on the landing page's phone picture).
- Free web version of the board (`FREE = true` in `site/app/index.html`): only horizontal-line presets work (angle 90, lines run the full width); the rest show greyed with "Paid". Angle slider and grid/rings/checker types locked. Phone apps set `FREE = false`.
- **Scott doesn't want the full version given away.** The landing page advertises the full software and never mentions free/paid/cost. "Open Dent Lines" opens the demo (horizontal patterns only). The full version on UAT/local is internal only, and the landing page there says so.
- Production serves the free board; UAT and local serve the full board (main.py swaps in `FREE = false`), so paid features are testable behind the UAT login. `/app/?free` shows the free version on UAT/local.
- Caveat: the free/full switch is only in the page's JavaScript, so a determined person could unlock the free web version. Fine for now; a real paywall later means the full app lives only in the phone apps (or behind sign-in).

## Waiting on Derek

- Free version has only 4 presets, and their names say "vertical" ("Single vertical", "Triple vertical", "Vertical thin", "Vertical soft") although the lines run horizontally on screen. Rename them, or add more horizontal presets?
- What does "paid version" link to? Nothing yet (no price or store; his call).
- Yes to create the repo and push.

## Decisions made (don't re-open)

- One repo, one site: landing page at `/`, the board at `/app/` (decision 2026-11-22, flat layout).
- Local port 8102.
- The GitHub Pages preview workflow is dropped; the board ships in the container like every other project.
- Landing page is static: no looping animation (Derek isn't sure about the home page's constant motion).

## Ideas / parked

- (Derek, 2026-12-02) "Tap to place a vertical line" mode: tap anywhere on the board to put a line there. Full version. Needs its own tap handling, since taps currently switch patterns or open the menu.
- Why the demo is horizontal-only: on a phone, horizontal lines are the short ones, so the demo is a little useful but not really.
- Capacitor wrap for the App Store and Google Play.
  - Phone apps: full brightness while the board is open (Derek, 2026-12-02). Android: window brightness, reverts by itself when the app leaves the front. iPhone: save the user's brightness on open, set 100%, restore it on background/close. Capacitor community "screen-brightness" plugin covers both.
- A service worker so the board truly works offline once installed (today it needs a connection to load).
- `thousandaires.trickledownmovement.com` has an identical copy of the board; it's to be removed (TDM, separate work).

The original folder, before the template was added, is kept in `archive/original-2026-11-19/` (git-ignored).
