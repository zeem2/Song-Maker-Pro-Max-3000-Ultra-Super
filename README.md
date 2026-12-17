# Song Maker Pro Max 3000 Ultra Super

A music studio that runs in the browser: beat sequencer, chord and bass piano rolls, 808 designer, sampler, vocals with auto-tune, a lyrics prompter, and song import with tempo/key detection and AI stem separation.

Everything runs on your own computer, in the browser. Your songs, lyrics, recordings and settings are saved in the browser you use; nothing is uploaded anywhere.

## What it can do

- Beat sequencer with mix-and-match drum sounds, fills, and an FX & Transitions kit
- Chords with a chord helper that suggests what comes next, a melody track with a melody generator, and an 808/bass designer
- Patterns (Verse, Chorus, Drop…) that you line up into a full song on the Arrange tab, with risers, impacts and build-ups
- Play notes with your computer keyboard (A–L) or a USB MIDI keyboard (Chrome/Edge), and record them live
- Record your voice with auto-tune, sampler, song import with AI stem splitting (Spleeter)
- Per-track effects and sidechain pump
- Export your song as an MP3, or every track as a separate MP3 in a zip, and save project files
- Works offline: open it once, press "Make it work offline" on the Mix & project tab, and you can install it as an app

## Heads up: this was made with AI

This whole project is 100% AI-generated. I didn't write the code myself — I described what I wanted to Claude (Anthropic's AI), and it built everything.

I just wanted a good DAW I could actually use at school, and this is how I got one. So please don't kill me for using AI 🙏

## Credits

- **AI stem separation:** [Spleeter](https://github.com/deezer/spleeter) by Deezer (MIT License). The four `spleeter-*.onnx` files are its pretrained 4-stem model (v1.4.0), converted to ONNX format.
- **ONNX Runtime Web** by Microsoft (MIT License): `ort-wasm.wasm` is the unmodified WebAssembly file from the `onnxruntime-web@1.31.1` npm package; the JavaScript part loads from jsDelivr.
