---
name: voiceover
description: Makes voiceovers on this computer for free with open voice models. Text to speech with 15 built-in voices, new voices made from a description, and a clone of the user's own voice. Use when the user asks for a voiceover, text to speech, to read or narrate a script out loud, to make, design or clone a voice, or to see or hear the voices.
---

# Voiceover

Everything runs on this computer through one script in this folder:

```bash
python3 <this folder>/voice.py <command>
```

On Windows, use `python` in place of `python3`. If Windows has no Python, run it as `uv run --no-project <this folder>/voice.py <command>`: uv brings its own Python.

Every command prints one JSON object on its last line. Read that line and tell the user what happened in plain words. The engine prints a few loading notes and a `[transformers]` warning before it; those are normal, not errors.

## Rules

- **First use:** run `check`. If `engine` or `models` is false, tell the user that setup installs a voice engine and downloads two voice models, once, and ask. `download_gb` in the answer is the size: about 4 GB on a Mac, about 8 GB on Windows, about 11 GB on Windows with an NVIDIA graphics card. After a yes, run `setup --yes` (it takes a few minutes, longer on Windows; run it in the background if you can). If `uv` is false, ask before installing it.
- **It needs a Mac with an M1 chip or newer, or a Windows PC.** If `supported` is false in `check`, say that plainly and stop.
- **On Windows, pass on what `speed` says in `check`** before the user agrees to setup. With an NVIDIA graphics card, lines are made on the card. Without one it still works, but every line is made on the processor, which is slow.
- **Never play audio unless the user asks.** Give the file path. **If you can show files inside the app** (the Claude desktop app), show the finished audio file there, so the user gets a player and presses play. Otherwise, if they ask to hear it, use `afplay <file>` on a Mac. On Windows, open it in their player: `start "" "<file>"`.
- **Write numbers and symbols out as words before you speak them.** "$22" becomes "twenty-two dollars", "2026" becomes "twenty twenty-six", "10%" becomes "ten percent", "v2.5" becomes "version two point five". The voice model reads digits and symbols wrong. Keep the rest of the user's wording exactly. If an unusual abbreviation comes out wrong, spell it the way it sounds.
- **Cloning is only for the user's own voice**, or a voice whose owner gave them clear permission. Before you clone, the user must say so in their own words. Then pass `--my-own-voice`. Never clone a celebrity, a public figure, or a voice taken from a video or recording the user does not own. If you are not sure, don't. Offer a voice made from a description instead.
- **Where files go:** if the user names a place, pass `--out` with a readable file name, such as `--out ~/Desktop/sourdough-intro.wav`. Without `--out`, the file goes to a `voiceovers` folder in the current folder, named after the voice and the time. Use `.wav`, or `.m4a` for a small file.
- **Long text goes in a file.** Write the script to a text file and pass `--file`.
- **Never overwrite a voice the user made.** If a name is taken, `design` and `clone` stop. Ask the user, then pick another name or pass `--replace`.

## What to run

| The user wants | Run |
|---|---|
| A voiceover of some text | `speak --voice Narrator --text "..."` |
| A script read aloud | write it to a file, then `speak --voice Documentary --file script.txt` |
| Slower or faster | add `--speed`: 0.9 a little slower, 0.8 clearly slower, 1.1 a little faster, 1.2 clearly faster. Range 0.7 to 1.3 |
| To see or hear the voices | `page` opens a page with a player for every voice in the browser. **If you can show files inside the app** (the Claude desktop app), run `page --no-open --out voices.html` instead and show that file in the app. `voices` gives a plain list |
| A new voice from a description | `design --name Captain --describe "a deep, gravelly British man in his sixties, calm and serious" --say "Welcome aboard."` The `file` in the answer is the `--say` line in the new voice |
| A voice with a mood | add `--mood excited` (or sad, calm, whispering) to `design`. It is saved as its own voice, so give it its own name |
| A clone of their own voice | `clone --name Damian --recording ~/Desktop/me.m4a --words "what is said in the recording" --my-own-voice` |
| A line in a voice they made | `speak --voice "Damian" --text "..."` |
| To delete a voice they made | `remove --name Damian` |
| "Write a script and voice it" | write the script yourself, write numbers out as words, save it to a file, then `speak --file` |

Put a name with a space in quotes: `--voice "News anchor"`. Names are matched loosely, so "the narrator voice" finds Narrator.

## The 15 built-in voices

Narrator, Documentary, Advert, Trailer, Vlogger, Storyteller, News anchor, Calm, Hype, Explainer, Aussie, Tech reviewer, Bedtime story, Coach, Luxury ad. `voices` gives a one-line description of each, plus the voices the user made.

## Writing a script to a length

The voices speak about 2.8 words a second. So 15 seconds is about 40 words, 30 seconds about 85 words, and a minute about 170 words. Calm and Trailer are slower; Hype and Advert are faster.

## Making a good voice

- **Describing a voice:** say who is speaking and how: man or woman, rough age, accent, pitch (deep, medium, high) and delivery (calm, fast, warm). The script checks the result and tries again if a man's voice comes out too high. A voice is made once and then stays the same on every line.
- **Cloning:** ask for 10 to 20 seconds of the user speaking normally in a quiet room, with no music. The usual recording files work (m4a, wav, mp3, aiff, flac). Under 5 seconds is refused; under 10 works but matches less well, so say so. Have them read these two sentences, so you know the words: "Every small project starts with a clear idea. Today I am recording a short sample in my normal voice, with enough space to finish each sentence." Pass exactly what was said as `--words`. Without the words the match is weaker.
- **If a line comes out wrong,** run it again. Every take is a little different, and nothing is counted.

## Limits to be honest about

- A Mac with an M1 chip or newer, or a Windows PC. Macs with an Intel chip don't work.
- On Windows without an NVIDIA graphics card it works, but slowly: a 10-second line takes about a minute, so a 5-minute script takes about half an hour. Say so before a long script, and run it in the background.
- On Windows with an NVIDIA card, lines are made on the card. That was not measured on a real card yet, so don't promise a speed.
- About 10 languages; English is the one that was tested.
- A saved voice cannot change mood from line to line. Make a second voice with `--mood` for that.
- A 10-second line takes about 6 seconds on an M1 Pro. The first line after a pause is slower.
- This is a free tool, not legal advice. The voice model (Qwen3-TTS) is Apache-2.0 licensed; tell the user to check the licence themselves before commercial use.

## If something fails

- `"error": "Not set up yet"`: run `check`, then follow the first rule.
- `"error": "No voice called ..."`: the answer lists the voices. Ask which one they meant.
- A warning about digits or symbols: rewrite those parts as words and run it again.
- On Windows with an NVIDIA card, an error that mentions CUDA or memory: set `VOICEOVER_DEVICE=cpu` and run the command again. That makes the line on the processor: slower, but it does not need the card. Tell the user.
- Anything else: run `selftest`. If that passes, show the user the error text.
