# DEPENDENCY ROULETTE — Organizer Package

## Contents
- `source/`: player-visible application source and frontend
- `rebuild/`: hidden scheduled dependency resolver and install worker
- `registry/internal/`: trusted baseline package `1.4.2`
- `flag/`: genuine and decoy flags (organizer-only)
- `walkthrough/`: reference payload, walkthrough, and regression solver
- `testing/`: pre-release checklist
- `ctfd/`: challenge import metadata
- `deploy/`: runtime Dockerfile, startup script, and local Compose setup
- `player_handout/`: files to distribute to players; contains no flag or worker

## Render Free deployment
See `RENDER_DEPLOY.md` and `render.yaml`. The Blueprint uses `plan: free`, no persistent disk, one Gunicorn worker, and temporary storage under `/tmp/roulette`. Set `FLAG_VALUE` as a Render dashboard secret.

Free services can sleep after inactivity and their filesystem is ephemeral. The in-process 90-second scheduler runs only while the service is awake. A restart resets the schedule and can erase staged packages and loot; this is a platform limitation and is documented in the player handout.

## Local Docker deployment
From this directory run:
```bash
docker compose -f deploy/docker-compose.yml up --build -d
```
Compose mounts the organizer flag as a read-only Docker secret and uses a local named volume. Do not use the Compose configuration as the Render Free deployment configuration.

## Regression
Run:
```bash
python3 walkthrough/solve.py
```
This invokes the actual resolver/worker against a temporary mock registry and verifies that the recovered proof matches the organizer flag.

## Release checks
The dependency manifest is intentionally included in the player handout and declares `acme-internal-utils>=1.4.2`. The public app stages uploads but never executes package code. Only the hidden scheduled worker performs resolution and installation. Run the regression and a live Render Free smoke test before releasing.
