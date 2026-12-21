# Claude Voiceover

A free skill for Claude Code that makes voiceovers on your own computer.

- **15 ready-made voices**: narrator, documentary, trailer, news anchor, storyteller and more.
- **New voices from a description**: "a deep, calm British man in his sixties".
- **A clone of your own voice** from a 15-second recording.
- No account, no credits. After the first setup, nothing leaves your computer.

It is a small wrapper around an open voice model, [Qwen3-TTS](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base) (Apache-2.0), run with [mlx-audio](https://pypi.org/project/mlx-audio/) (MIT) on a Mac, and with PyTorch and [qwen-tts](https://pypi.org/project/qwen-tts/) (Apache-2.0) on Windows.

## What you need

- Claude Code.
- A Mac with an M1 chip or newer, or a Windows 10 or 11 PC.
- On a Mac: about 5 GB of free disk (setup downloads about 4 GB, once).
- On Windows: about 10 GB of free disk (setup downloads about 8 GB, once). With an NVIDIA graphics card it is about 13 GB (it downloads about 11 GB). An NVIDIA card makes it fast. Without one it still works, but slowly.
- Ideally 16 GB of memory.

## Install

Paste this into Claude Code:

```text
Install the voiceover skill from https://github.com/Itsme23476/claude-voiceover
and set it up on this computer.
```

For an agent doing the install:

1. `git clone https://github.com/Itsme23476/claude-voiceover ~/.claude/skills/voiceover`
2. `python3 ~/.claude/skills/voiceover/voice.py check`. On Windows use `python`, or `uv run --no-project` if there is no Python.
3. Tell the user how much setup downloads, once (`download_gb` in the answer: about 4 GB on a Mac, 8 to 11 GB on Windows), and ask. On Windows also tell them what `speed` says. If `uv` is missing, ask before installing it. On a Mac: `curl -LsSf https://astral.sh/uv/install.sh | sh`. On Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`.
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

- It needs Claude Code, and a Mac with an M1 chip or newer or a Windows PC. Macs with an Intel chip don't work.
- About 10 languages; English is the one that was tested.
- No dubbing, no emotion slider, 15 voices and not thousands.
- Slower than a cloud service: a 10-second line takes about 6 seconds on an M1 Pro.
- On Windows without an NVIDIA graphics card it is much slower: a 10-second line takes about a minute (measured on a 4-core test machine).
- On Windows, every command is tested on a real Windows machine without a graphics card (see `.github/workflows/windows.yml`). The install for NVIDIA cards is tested too, but making voices on a real NVIDIA card is not yet: the test machine has none. If your card gives an error, tell Claude to run it on the processor, and please open an issue.
- Windows PCs with an ARM chip (Snapdragon) are not tested.
- Numbers and symbols are read wrong unless they are written out as words. The skill tells Claude to do that for you.

## Rules

Only clone your own voice, or a voice whose owner gave you clear permission. Claude only clones a voice after you say that it is yours. If you publish a realistic AI voice saying things a real person never said, label it where the platform asks for it.

## Remove it

Delete `~/.claude/skills/voiceover` (the skill) and `~/.claude-voiceover` (the engine, the models and the voices you made). On Windows, both are in your user folder.

## Licence

The code is MIT. The voice model has its own licence (Apache-2.0); check it yourself before commercial use. The 15 built-in voices are synthetic: they were made from written descriptions, not from recordings of real people.
