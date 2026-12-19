# Song Maker Pro Max 3000 Ultra Super

A music studio that runs in the browser: beat sequencer, chord and bass piano rolls, 808 designer, sampler, vocals with auto-tune, a lyrics prompter, and song import with tempo/key detection and AI stem separation.

Everything runs on your own computer, in the browser. Your songs, lyrics, recordings and settings are saved in the browser you use; nothing is uploaded anywhere.

## What it can do

- Beat sequencer with mix-and-match drum sounds, fills, and an FX & Transitions kit
- Chords with a chord helper, a melody track with a melody generator, and an 808/bass designer
- Patterns (Verse, Chorus, Drop…) lined up into a full song on the Arrange tab, with transitions
- Audio lanes on the Arrange tab: drop in loops or record takes, then move, trim, cut and fade clips
- Automation (volume, filter, reverb, echo), per-track EQ and effects, sidechain pump and an Auto-mix button
- Play notes with your computer keyboard (A–L) or a USB MIDI keyboard, and record them live
- Record your voice with auto-tune, sampler, song import with AI stem splitting (Spleeter)
- Share a play link with a visualizer and a "Remix this" button
- Live jam: edit the same song with friends at the same time (uses your own free Firebase project)
- Hover tips and step-by-step mini lessons
- Export MP3 or every track as separate MP3s, save project files, and use it offline as an app

## Heads up: this was made with AI

This whole project is 100% AI-generated. I didn't write the code myself — I described what I wanted to Claude (Anthropic's AI), and it built everything.

I just wanted a good DAW I could actually use at school, and this is how I got one. So please don't kill me for using AI 🙏

## Credits

- **AI stem separation:** [Spleeter](https://github.com/deezer/spleeter) by Deezer (MIT License). The four `spleeter-*.onnx` files are its pretrained 4-stem model (v1.4.0), converted to ONNX format.
- **ONNX Runtime Web** by Microsoft (MIT License): `ort-wasm.wasm` is the unmodified WebAssembly file from the `onnxruntime-web@1.31.1` npm package; the JavaScript part loads from jsDelivr.
