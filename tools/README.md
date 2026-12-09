# Make the natural voice (ElevenLabs) on a Windows PC

This makes one small mp3 per affirmation with an ElevenLabs voice. The app plays
those files and uses the phone voice for any phrase that does not have one yet.

All 320 phrases add up to about **13,500 characters**. ElevenLabs bills by
character, so check your plan first:

- The free plan gives about 10,000 a month, which is not quite enough. You can do
  most of the list now and the rest next month, since the script picks up where it stopped.
- The Starter plan (about $5 for a month) covers all of it in one go with room to spare
  for trying a few voices. You can cancel after one month and keep the files.

## 1. Install Python (one time, about 3 minutes)

1. Go to https://www.python.org/downloads/ and click the big yellow **Download Python** button.
2. Open the file you downloaded.
3. On the first screen, tick **Add python.exe to PATH** at the bottom, then click **Install Now**.
4. Click **Close** when it finishes.

## 2. Get the app files

1. Go to https://github.com/danspengeman-creator/affirmations
2. Click the green **Code** button, then **Download ZIP**.
3. Open your Downloads folder, right-click **affirmations-main.zip** and choose **Extract All**.
4. Change the folder to `C:\Users\<you>\Documents` and click **Extract**.
   You now have `Documents\affirmations-main` with a `tools` folder inside.

## 3. Get your ElevenLabs API key

1. Sign in at https://elevenlabs.io
2. Open **Developers** (bottom left), then **API Keys**, then **Create API key**.
3. Give it a name like "affirmations". If it asks about permissions, turn on
   **Text to Speech**, **Voices** (read) and **User** (read). Everything else can stay off.
4. Click **Create** and **Copy** the key. Keep it private, like a password.
   The script never saves it, so you will paste it each time you run it.

## 4. Pick a voice

The script is set to use **Jenna**. It looks the voice up by name in your
**My Voices** list on ElevenLabs, so:

- If Jenna came from the **Voice Library**, open her there and click **Add to my voices** first.
  (Voice Library voices only work through the API on a paid plan.)
- To check, double-click **list-voices.bat**. It prints every voice the script can use.
- To hear it first, double-click **test-voice.bat**. Paste your key (right-click pastes, and
  nothing shows while you paste, which is normal), press Enter, then type `y`. The window
  shows **Voice: Jenna ...** at the top. It makes 3 files in the `audio` folder. Double-click
  one to listen. This uses about 100 characters.
- To use a different voice later, right-click **make_voice.py**, choose **Edit in Notepad**,
  change the name after `VOICE =` near the top (keep the quotes) and save. Files made in
  the old voice get remade automatically on the next run.

## 5. Make all the audio

1. Double-click **make-voice.bat** in the `tools` folder.
2. Paste your key and press Enter.
3. It shows how many characters it will use and how many you have left. Type `y` and press Enter.
4. It takes about 5 to 10 minutes. You can close the window any time. Double-click it again
   later and it skips the files that are already done.

When it says **Done**, the files are in `Documents\affirmations-main\audio`
(320 mp3 files plus `manifest.json`, about 8 MB in all).

## 6. Put the audio on the live site

Easiest: tell Claude in the project thread that the audio is done. Claude can read the
`audio` folder from your PC and publish it for you.

Or do it yourself on GitHub:

1. Go to https://github.com/danspengeman-creator/affirmations
2. Click **Add file**, then **Upload files**.
3. Drag the whole `audio` folder from File Explorer onto the page.
   GitHub takes up to 100 files at a time, so you may need to do this in a few rounds.
   Upload `manifest.json` in the last round.
4. Click **Commit changes**.

The site updates within a few minutes. On the phone, open the app, tap the settings gear
and you will see **Recorded voice** selected. Tap **Save audio for offline** once on Wi-Fi
so it works with no signal.

## Changing phrases later

If phrases in `index.html` change, run **make-voice.bat** again. It only remakes the phrases
whose words changed, so it costs very little.

## If something goes wrong

- **"Python is not installed"**: redo step 1 and make sure **Add python.exe to PATH** is ticked.
- **"key is not valid"** or **401**: copy the key again from ElevenLabs. Make sure Text to Speech is allowed.
- **"out of credits"**: everything made so far is kept. Rerun after your credits reset or after upgrading.
- **"model was not accepted"**: open `make_voice.py`, change `MODEL_ID = "eleven_v4"` to
  `MODEL_ID = "eleven_multilingual_v2"`, save and run again.
