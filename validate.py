# Run `python3 validate.py` before every push: one bad entry leaves fresh installs with no studies.
import json, re, sys, pathlib

HERE = pathlib.Path(__file__).parent
TRACK_TYPE = pathlib.Path.home() / "projects/TimedSketch/TimedSketchShared/Sources/Networking/TrackType.swift"
NON_STUDY_NAMES = {"onboarding_warmups", "daily_challenges"}

study_names = set(re.findall(r'^\s*case \w+ = "([a-z0-9_]+)"', TRACK_TYPE.read_text(), re.M)) - {"unknown"}
known_names = study_names | NON_STUDY_NAMES

try:
    tracks = json.loads((HERE / "curated.json").read_text())["tracks"]
except (json.JSONDecodeError, KeyError) as error:
    sys.exit(f"curated.json is not valid: {error}")

errors, seen = [], set()
for index, entry in enumerate(tracks):
    name, urls = entry.get("name"), entry.get("urls")
    label = f'entry {index} ("{name}")'
    if not isinstance(name, str):
        errors.append(f"{label}: missing name")
        continue
    if name in seen:
        errors.append(f"{label}: duplicate name")
    seen.add(name)
    if name not in known_names:
        errors.append(f'{label}: not a TrackType raw value (typo? new study not in TrackType.swift yet?)')
    if not isinstance(urls, list) or not urls:
        errors.append(f"{label}: urls must be a non-empty list")
    elif not all(isinstance(url, str) and url.startswith("https://") for url in urls):
        errors.append(f"{label}: every url must be a quoted https:// string")

for name in sorted(study_names - seen):
    errors.append(f'"{name}": in TrackType.swift but has no curated.json entry (the study would show empty)')

if errors:
    sys.exit("curated.json failed:\n" + "\n".join(errors))
print(f"curated.json OK: {len(tracks)} entries")
