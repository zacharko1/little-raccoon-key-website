# Little Raccoon Key website (Staging V3)

Start here:
1. `docs/CHANGES_V3.md`: what changed from V2
2. `docs/LAUNCH.md`: production launch instructions
3. `docs/BACKEND_SETUP.md`: connect the inquiry form to hello@ (the one remaining launch requirement)
4. `docs/OWNER_APPROVALS.md`: approvals needed, claims to verify, photography and materials needed
5. `docs/QA_REPORT.md`: tests run and remaining issues
6. `docs/FAQ_PENDING_APPROVAL.md`: FAQ answers waiting for your confirmation

**Deploy on Vercel:** push this repository to GitHub, then import it in Vercel. No settings to change, because `vercel.json` handles the build, clean URLs, redirects and headers. Step-by-step instructions are in `docs/LAUNCH.md`.

Local build: `python3 build.py --mode=production` (or `staging`, or `preview` for relative-link review copies). Python 3.9+, no other dependencies. A prebuilt production site is committed in `dist/`.
