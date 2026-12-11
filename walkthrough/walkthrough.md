# Organizer Walkthrough — Dependency Roulette

## Primary path: dependency confusion

The player-facing dependency manifest declares `acme-internal-utils>=1.4.2`. The internal feed contains the legitimate package at version `1.4.2`. The hidden worker reads the manifest, merges internal-feed and staged-feed candidates, and selects the highest satisfying version.

The upload endpoint accepts a package archive into the staged feed but does not execute it. The intended exploit is to submit a higher version (the reference payload uses `9.9.9`) with matching package metadata and a Python `setup.py` install hook. The scheduled rebuild executes the selected package's install hook. The hook reads the configured `FLAG_PATH` and writes the proof to the configured `LOOT_PATH`. Players retrieve it from `/api/rebuild-artifact` after the rebuild.

## Reproduction on the organizer package

```bash
python3 walkthrough/make_payload.py
curl -i -F 'artifact=@walkthrough/dependency-confusion-payload.zip' https://YOUR-SERVICE.onrender.com/registry/upload
# Wait for the next rebuild window shown by /api/status (up to 90 seconds while awake).
curl https://YOUR-SERVICE.onrender.com/api/rebuild-artifact
```

The upload endpoint only stages the ZIP. It cannot read the flag directly. The scheduled worker is the execution boundary.

## Local regression

```bash
python3 walkthrough/solve.py
```

This creates a temporary mock registry, invokes the actual rebuild worker, and checks that the recovered proof matches the organizer flag. It does not require Docker or a live server.

## Decoys

- Pillow 8.4.0 appears in `requirements.txt`, but the upload route never calls Pillow. No image-processing CVE is part of this exploit path.
- `flag/decoys.txt` contains a fake registry-admin flag. It is not the objective.

## Render Free deployment

Use the private organizer repository and `render.yaml`. The service is configured with `plan: free`, one Gunicorn worker, no persistent disk, and temporary storage under `/tmp/roulette`. Set `FLAG_VALUE` as a Render dashboard secret. `deploy/start.sh` writes it to `FLAG_PATH` with restrictive permissions before dropping privileges to the `nightfall` user.

Free services may sleep after inactivity. The in-process scheduler runs only while the instance is awake. A wake/restart resets the 90-second schedule, and temporary staging/loot files can be lost on restart or redeploy. This limitation is documented in the player handout; test the live instance before the event and keep the event window short.

## Local Docker deployment

```bash
docker compose -f deploy/docker-compose.yml up --build -d
```

Compose mounts `flag/flag.txt` as a read-only Docker secret and uses a local named volume. This is for local testing, not the Render Free Blueprint.

## Difficulty calibration

The intended chain requires identifying the unpinned dependency source, understanding the staged-feed resolver, crafting a compatible package archive with an install hook, and timing the rebuild. The 1700-point / Insane label is a target; confirm with blind playtesting before release.
