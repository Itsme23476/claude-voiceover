# Claude Voiceover

A free skill for Claude Code that makes voiceovers on your own computer.

- **15 ready-made voices**: narrator, documentary, trailer, news anchor, storyteller and more.
- **New voices from a description**: "a deep, calm British man in his sixties".
- **A clone of your own voice** from a 15-second recording.
- No account, no credits. After the first setup, nothing leaves your computer.

It is a small wrapper around an open voice model, [Qwen3-TTS](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base) (Apache-2.0), run with [mlx-audio](https://pypi.org/project/mlx-audio/) (MIT).

## What you need

- Claude Code.
- A Mac with an M1 chip or newer. Windows is not supported yet.
- About 5 GB of free disk (setup downloads about 4 GB, once), and ideally 16 GB of memory.

## Install

Paste this into Claude Code:

```text
Install the voiceover skill from https://github.com/Itsme23476/claude-voiceover
and set it up on this computer.
```

For an agent doing the install:

1. `git clone https://github.com/Itsme23476/claude-voiceover ~/.claude/skills/voiceover`
2. `python3 ~/.claude/skills/voiceover/voice.py check`
3. Tell the user that setup downloads about 4 GB once, and ask. If `uv` is missing, ask before installing it (`curl -LsSf https://astral.sh/uv/install.sh | sh`).
4. `python3 ~/.claude/skills/voiceover/voice.py setup --yes`
5. Make a short test line: `python3 ~/.claude/skills/voiceover/voice.py speak --voice Narrator --text "Hello there."`
6. Claude Code lists the skill in new sessions. In this session, read `~/.claude/skills/voiceover/SKILL.md` and follow it.

## Use

Just ask Claude Code:

```text
Make a voiceover of this line in the Narrator voice: You can now create AI voiceovers for free, on your own computer.
Show me the voices.
Read this in the Documentary voice, a little slower: ...
Make a new voice called Captain: a deep, gravelly British man in his sixties, calm and serious.
Clone my voice from the recording on my Desktop and call it Damian. It is my own voice, and I read your two sample sentences in it.
Write a 30-second intro for a video about sourdough, then turn it into a voiceover in the Damian voice.
```

## Honest limits

- Mac only for now, and it needs Claude Code.
- About 10 languages; English is the one that was tested.
- No dubbing, no emotion slider, 15 voices and not thousands.
- Slower than a cloud service: a 10-second line takes about 6 seconds on an M1 Pro.
- Numbers and symbols are read wrong unless they are written out as words. The skill tells Claude to do that for you.

## Rules

Only clone your own voice, or a voice whose owner gave you clear permission. Claude only clones a voice after you say that it is yours. If you publish a realistic AI voice saying things a real person never said, label it where the platform asks for it.

## Remove it

Delete `~/.claude/skills/voiceover` (the skill) and `~/.claude-voiceover` (the engine, the models and the voices you made).

## Licence

The code is MIT. The voice model has its own licence (Apache-2.0); check it yourself before commercial use. The 15 built-in voices are synthetic: they were made from written descriptions, not from recordings of real people.
