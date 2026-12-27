<p align="center">
  <img src="docs/assets/hero.svg" width="100%" alt="ShipShow. Turn a shit show into a ship show: narrated videos of what your agents did, and the calls they need from you. Beside the name, a 1:41 decision video asking: close the invoice leak? Three options, routes off, an ownership check and row-level security, with the ownership check recommended.">
</p>

Your agents work faster than you can follow. ShipShow turns what they did, and each call they need from you, into a short narrated video, so you decide knowing what you are deciding. It runs on your own machine.

<p align="center">
  <img src="docs/assets/demo.gif" width="720" alt="A scene from a ShipShow decision video: a request crosses four layers, firewall, load balancer, API and database; the firewall card says it never sees the owner, and a BUG LIVES HERE tag lands on the API as the voice says it, with each caption word lighting up as it is spoken.">
  <br>
  <sub>Each thing appears as the voice names it. From <a href="videos/invoice-leak">a decision video</a>: a coding agent found a security hole and needs your call.</sub>
</p>

https://github.com/user-attachments/assets/5421baa1-c54d-4151-8cf4-6e5e20be889e

<p align="center"><sub>The pitch, 57 seconds, made with ShipShow. <a href="videos/why-shipshow">Its script, scenes and review.</a></sub></p>

<p align="center">
  <a href="https://x.com/karpathy/status/2105819303471976479"><img src="docs/assets/karpathy.png" width="640" alt="Andrej Karpathy (@karpathy) on X: Explainer videos. The output format I am most bullish on is fully custom / bespoke explainer videos generated on any arbitrary topic. Experiment with things like &quot;Create a 3b1b style video explainer on X. Use my ElevenLabs API key for audio narration&quot;. (you'd need an API key for the latter or you can ask your LLM to find you decent free alternatives that use your local compute). This is actually starting to work! In summary: As LLMs get better, they will do more and more of the legwork autonomously, and a lot more of our work will rise up the abstractions into oversight and understanding."></a>
  <br>
  <sub>Why videos: <a href="https://x.com/karpathy/status/2105819303471976479">Andrej Karpathy's post</a>, excerpted. ShipShow's voice and render are the free alternative on your local compute that he mentions.</sub>
</p>

## How it works

<p align="center">
  <img src="docs/assets/how-it-works.svg" width="100%" alt="Five steps. Ask: a question, or a call your agent needs. Script and scenes: a fresh agent writes them from the code. Voice: Kokoro or OmniVoice, on your machine. Render: HyperFrames shows each thing on its word. Critics: fresh agents judge it until it passes; a failing round loops back to the script and scenes to be fixed and judged again. Then an MP4 you watch before you decide.">
  <br>
  <sub>Ask &rarr; Script + scenes &rarr; Voice &rarr; Render &rarr; Critics &rarr; MP4</sub>
</p>

[Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) or [OmniVoice](https://github.com/k2-fsa/OmniVoice) does the voice and [HyperFrames](https://hyperframes.heygen.com) draws and records the scenes. Your agent writes the script and the scenes, and a panel of critic agents decides when the video is done.

<p align="center">
  <img src="docs/assets/critics.svg" width="100%" alt="The critics: fresh agents, one question each; the agent that made the video never judges it. Eleven numbered cards: accuracy, is every claim true? Clarity, will they follow it? Pacing, can they keep up? Sync, is it shown when it is said? Visuals, is every frame readable? Consistency, one name for one thing? Engagement, would they keep watching? Novelty, could they predict it? Outsider, could an engineer from another field follow it? Decision, can they make the call? Grounding, is the evidence real?">
  <br>
  <sub>Accuracy &middot; Clarity &middot; Pacing &middot; Sync &middot; Visuals &middot; Consistency &middot; Engagement &middot; Novelty &middot; Outsider &middot; Decision &middot; Grounding</sub>
</p>

## Install as a Claude Code plugin

```
claude plugin install shipshow --marketplace latent-variable/shipshow
```

Needs Claude Code 2.1.275 or later. The plugin is available from `main`. Three skills work in any repository: `code-context`, `change-context` and `evidence-standard`. The rest (briefs, plans, scripts, hand-backs, `explainer-video`, `critic-loop` and the critics) feed or judge the video pipeline, which needs this repo cloned and set up as below.

## Set it up

Node.js 22+, Python 3.10 to 3.13 (not newer: the pinned Kokoro does not support it) and ffmpeg (tested on macOS):

```
npm install
npm run setup
npm run doctor
npm run make -- videos/how-it-works
```

The first run downloads the voice model (about 340 MB) and, if needed, a headless Chrome (about 190 MB). Then ask your agent for one:

> Make me a ShipShow video on the retry logic you just wrote. I need to decide whether to ship it today.

## Make it yours

Tell your agent how you like your videos ("faster", "open with the decision", "always show the code") and it keeps that in `local/`, which never leaves your machine, along with videos about private code. Videos play at 1.25 times a relaxed pace by default; `npm run make -- <folder> --speed 1.5` tries another.

**Build on it from your own repo.** A team can pin a ShipShow commit and keep its videos, theme, rules and voices in its own repo: `SHIPSHOW_LOCAL` points at that layer (what `local/` holds), `SHIPSHOW_VENVS` at a shared folder for the Python environments, and `SHIPSHOW_OUT` at where renders go. Moving the pin brings ShipShow's improvements in.

**A better voice, or your own.** On a Mac with Apple Silicon, `npm run setup:omnivoice` adds [OmniVoice](https://github.com/k2-fsa/OmniVoice): speech we find clearer and more natural, and it can clone a voice from a few seconds of recording. Put a clip at `local/voices/<name>.wav` (yours, or someone who agreed), and `npm run make -- <folder> --engine omnivoice --voice <name>` tries it. For a video where the tone is the point, `npm run setup:drama` adds [Fish Audio Drama 3](https://huggingface.co/fishaudio/drama-3), which you direct from the script: `[deadpan] Like animals.` is said deadpan, and the caption reads "Like animals." (`--engine drama`; it needs about 40 GB of free memory). `npm run setup:listen` adds a second listen: NVIDIA's Parakeet hears the finished narration against the script and lists what to check. Kokoro stays the default and runs anywhere. Review effort is yours too: a `quick` review takes about a minute of critics, `thorough` up to five, and `npm run critics -- <folder>` shows the roster, plan and spend, and adding `--run` runs the critics on Codex.

Every video takes a theme: colours, fonts, layout and motion in one folder. Ship with `shipshow`, `paper`, `launch`, `buildday` (the look of [our pitch](videos/why-shipshow), from the LA AI Hackathon's page, with captions that light each word as it is spoken) `lofi` (a late-night study room: a dusk sky over a city skyline, drifting light, dust and film grain), `signal` (near-black, a highlighter yellow and big grotesque type, for a video that argues a point) `chalk` (a blackboard at night, chalk dust in the lamplight, an eraser wipe between scenes, for math and theory) `ripple` (a ripple tank at night, deep water lit by drifting pools of light, for waves and geometry) `vault` (gunmetal steel under a camera feed's scanlines, alarm red, coin gold and ice blue, for a heist or money on the move), `archive` (sepia paper, typewriter ink and a red rubber stamp, for history sections or one section's mood) `redline` (a text editor with an AI's tracked changes and margin comments, for a video about editing what a model is made of) or `stadium` (a floodlit night stadium with a results board, for a video about a leaderboard or a race), or have your agent build one from a client's brand; `--theme paper` previews any theme on any video. A video can also carry a music bed, which drops under the voice while it speaks, and a few sound effects on the cues that move (`data-sfx="whoosh"`), synthesized, sparse and set under the voice.

A scene can also be drawn in 3D: with [Blender](https://www.blender.org) 5 or newer installed, an agent writes the shot as a script beside the video, and it is lit, moved and cut to the voice like every other scene (`skills/blender-scene`, example [`videos/lock-and-door`](videos/lock-and-door)). Without Blender, everything else works as before.

<p align="center">
  <img src="docs/assets/themes.jpg" width="100%" alt="The same moment of the same video in four themes: shipshow, dark navy with orange; paper, warm cream with serif headlines and deep red; launch, violet night with hot pink and cyan; buildday, deep space navy with ember and ice blue and a planet horizon.">
  <br>
  <sub>Same video, same frame: <code>shipshow</code>, <code>paper</code>, <code>launch</code> and <code>buildday</code>.</sub>
</p>

## How we work

- **Use it on your own work**, then turn whatever got in the way into a pull request.
- **A bar you keep wishing a video met becomes a critic.**
- **Every change is a pull request**, with CI and an automated review before it merges.

Everything about the code, the skills and the commands is in [AGENTS.md](AGENTS.md).

<sub>Made for a hackathon. MIT licensed. Kokoro-82M and HyperFrames are Apache 2.0, and so is OmniVoice's code (its weights have their own card); Drama 3 is under the Fish Audio Community License (free under $500K a year in revenue, and never as a hosted service); the `eve` voice is VCTK speaker p361, CC BY 4.0; GSAP is under its free <a href="https://gsap.com/standard-license">standard license</a>.</sub>
