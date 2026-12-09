#!/usr/bin/env python3
"""
Make one ElevenLabs mp3 per affirmation for the Affirmations app.

Easiest way on Windows: double-click make-voice.bat in this folder.

What it does
  1. Reads every phrase from ../index.html (so the list never gets out of sync).
  2. Shows how many characters it will use and asks before spending anything.
  3. Saves ../audio/<id>.mp3 (for example audio/worth-001.mp3) at 64 kbps.
  4. Skips files that are already done, so you can stop and rerun any time.
  5. Writes ../audio/manifest.json, which tells the app which phrases have audio.

Your API key
  The script reads the ELEVENLABS_API_KEY environment variable. If that is not
  set it asks you to paste the key (it stays hidden and is never saved).

Options
  --voice ID      use a different voice (see --list-voices)
  --list-voices   print the voices on your account with their IDs, then stop
  --test          only make the first 3 phrases so you can hear the voice first
  --redo          make every file again (for example after changing voice)
  --yes           do not ask before starting
"""
import argparse
import getpass
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

# ----------------------------------------------------------------------------
# Settings you might want to change
# ----------------------------------------------------------------------------
# "George": a warm, calm premade voice that every ElevenLabs account has.
# Run with --list-voices to see others, then put the ID you like here.
VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"
# Newest high quality model. If your plan rejects it, try "eleven_multilingual_v2".
MODEL_ID = "eleven_v4"
# 64 kbps keeps each file around 25 KB while still sounding clean on a phone.
OUTPUT_FORMAT = "mp3_44100_64"
# Leave as None to use the voice's own defaults. Example for a steadier read:
# VOICE_SETTINGS = {"stability": 0.6, "similarity_boost": 0.75}
VOICE_SETTINGS = None
# ----------------------------------------------------------------------------

API = "https://api.elevenlabs.io/v1"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, "index.html")
AUDIO_DIR = os.path.join(ROOT, "audio")
MANIFEST = os.path.join(AUDIO_DIR, "manifest.json")


def load_phrases():
    with open(INDEX, encoding="utf-8") as f:
        html = f.read()
    m = re.search(r"const THEMES = (\[.*?\n\]);", html, re.S)
    if not m:
        sys.exit("Could not find the phrase list in index.html.")
    phrases = []
    for theme in json.loads(m.group(1)):
        for i, text in enumerate(theme["items"], start=1):
            phrases.append((f"{theme['id']}-{i:03d}", text))
    return phrases


def fingerprint(text, voice, model):
    """Short code that changes if the words, voice or model change."""
    return hashlib.sha1(f"{text}|{voice}|{model}|{OUTPUT_FORMAT}".encode("utf-8")).hexdigest()[:10]


def request(method, path, key, body=None, accept="application/json"):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("xi-api-key", key)
    req.add_header("Accept", accept)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def error_text(e):
    try:
        body = e.read().decode("utf-8", "replace")
        detail = json.loads(body).get("detail", body)
        if isinstance(detail, dict):
            return f"{detail.get('status', '')} {detail.get('message', '')}".strip()
        return str(detail)
    except Exception:
        return str(e)


def get_key():
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if key:
        print("Using the API key from ELEVENLABS_API_KEY.")
        return key
    print("Paste your ElevenLabs API key and press Enter.")
    print("(Nothing shows while you paste. That is normal. Right-click pastes in this window.)")
    key = getpass.getpass("API key: ").strip()
    if not key:
        sys.exit("No key entered.")
    return key


def list_voices(key):
    data = json.loads(request("GET", "/voices", key))
    voices = sorted(data.get("voices", []), key=lambda v: (v.get("category") != "premade", v.get("name", "")))
    print(f"\n{'Voice ID':<24} {'Name':<22} Description")
    for v in voices:
        labels = v.get("labels") or {}
        desc = ", ".join(x for x in (labels.get("gender"), labels.get("accent"), labels.get("description") or labels.get("descriptive"), labels.get("age")) if x)
        print(f"{v['voice_id']:<24} {v.get('name', '')[:22]:<22} {desc}")
    print("\nTo use one, run:  make-voice.bat --voice THE_ID  (or edit VOICE_ID at the top of make_voice.py)")


def show_balance(key):
    try:
        sub = json.loads(request("GET", "/user/subscription", key))
        used, limit = sub.get("character_count"), sub.get("character_limit")
        if used is not None and limit:
            print(f"Your plan ({sub.get('tier', '?')}): {limit - used:,} of {limit:,} credits left this month.")
            return limit - used
    except urllib.error.HTTPError as e:
        if e.code == 401:
            msg = error_text(e)
            if "invalid" in msg.lower():
                sys.exit("ElevenLabs says that API key is not valid. Copy it again and retry.")
        print("(Could not read your plan balance. That is fine if your key has limited permissions.)")
    except Exception:
        print("(Could not read your plan balance.)")
    return None


def make_one(key, voice, text):
    body = {"text": text, "model_id": MODEL_ID}
    if VOICE_SETTINGS:
        body["voice_settings"] = VOICE_SETTINGS
    path = f"/text-to-speech/{voice}?output_format={OUTPUT_FORMAT}"
    for attempt in range(6):
        try:
            return request("POST", path, key, body, accept="audio/mpeg")
        except urllib.error.HTTPError as e:
            msg = error_text(e)
            if e.code == 429 or e.code >= 500:
                wait = 5 * (attempt + 1)
                print(f"    busy ({e.code}), waiting {wait} seconds...")
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except urllib.error.URLError as e:
            wait = 5 * (attempt + 1)
            print(f"    network problem ({e.reason}), waiting {wait} seconds...")
            time.sleep(wait)
    raise RuntimeError("gave up after several retries")


def main():
    ap = argparse.ArgumentParser(description="Make ElevenLabs audio for the Affirmations app.")
    ap.add_argument("--voice", default=VOICE_ID)
    ap.add_argument("--list-voices", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--yes", action="store_true")
    args = ap.parse_args()

    key = get_key()
    if args.list_voices:
        list_voices(key)
        return

    os.makedirs(AUDIO_DIR, exist_ok=True)
    manifest = {"files": {}}
    if os.path.exists(MANIFEST):
        try:
            with open(MANIFEST, encoding="utf-8") as f:
                manifest = json.load(f)
        except Exception:
            pass
    files = manifest.setdefault("files", {})

    phrases = load_phrases()
    if args.test:
        phrases = phrases[:3]

    todo = []
    for pid, text in phrases:
        fp = fingerprint(text, args.voice, MODEL_ID)
        path = os.path.join(AUDIO_DIR, pid + ".mp3")
        if not args.redo and os.path.exists(path) and os.path.getsize(path) > 0 and files.get(pid) == fp:
            continue
        todo.append((pid, text, fp, path))

    chars = sum(len(t) for _, t, _, _ in todo)
    print(f"\n{len(phrases)} phrases. {len(phrases) - len(todo)} already done. {len(todo)} to make.")
    print(f"This run will use about {chars:,} characters (credits).")
    left = show_balance(key)
    if not todo:
        print("Nothing to do. All audio is up to date.")
        return
    if left is not None and left < chars:
        print("Heads up: that is more than you have left. The script will make as many as it can,")
        print("then stop. Rerun it next month or after upgrading and it picks up where it stopped.")
    if not args.yes:
        if input("\nStart? Type y and press Enter: ").strip().lower() not in ("y", "yes"):
            print("Stopped. Nothing was spent.")
            return

    made = 0
    start = time.time()
    for n, (pid, text, fp, path) in enumerate(todo, start=1):
        print(f"[{n}/{len(todo)}] {pid}: {text}")
        try:
            audio = make_one(key, args.voice, text)
        except RuntimeError as e:
            msg = str(e)
            print(f"\nStopped on {pid}: {msg}")
            low = msg.lower()
            if "quota" in low or "credits" in low or "limit" in low:
                print("You are out of credits for now. Everything made so far is saved.")
            elif "model" in low:
                print('The model was not accepted. Open make_voice.py and set MODEL_ID = "eleven_multilingual_v2".')
            elif "401" in msg:
                print("The key was refused. Check it is copied correctly and has Text to Speech access.")
            elif "voice" in low:
                print("That voice ID was not found. Run make-voice.bat --list-voices to see yours.")
            break
        tmp = path + ".part"
        with open(tmp, "wb") as f:
            f.write(audio)
        os.replace(tmp, path)
        files[pid] = fp
        made += 1
        # Save progress every few files so a closed window loses nothing.
        if made % 10 == 0:
            write_manifest(manifest)
    write_manifest(manifest)
    mins = (time.time() - start) / 60
    print(f"\nDone. Made {made} file(s) in {mins:.1f} minutes. {len(files)} phrases now have audio.")
    print(f"Files are in: {AUDIO_DIR}")


def write_manifest(manifest):
    manifest["model"] = MODEL_ID
    manifest["format"] = OUTPUT_FORMAT
    manifest["files"] = dict(sorted(manifest["files"].items()))
    tmp = MANIFEST + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)
    os.replace(tmp, MANIFEST)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped. Rerun any time to continue where you left off.")
