# Song Maker Pro Max 3000 Ultra Super

A music studio that runs in the browser: beat sequencer, chord and bass piano rolls, 808 designer, sampler, vocals with auto-tune, a lyrics prompter, and song import with tempo/key detection and AI stem separation.

Everything runs on your own computer, in the browser. Your songs, lyrics, recordings and settings are saved in the browser you use; nothing is uploaded anywhere.

## Heads up: this was made with AI

This whole project is 100% AI-generated. I didn't write the code myself — I described what I wanted to Claude (Anthropic's AI), and it built everything.

I just wanted a good DAW I could actually use at school, and this is how I got one. So please don't kill me for using AI 🙏

## Credits

- **AI stem separation:** [Spleeter](https://github.com/deezer/spleeter) by Deezer (MIT License). The four `spleeter-*.onnx` files are its pretrained 4-stem model (v1.4.0), converted to ONNX format.
- **ONNX Runtime Web** by Microsoft (MIT License): `ort-wasm.wasm` is the unmodified WebAssembly file from the `onnxruntime-web@1.31.1` npm package; the JavaScript part loads from jsDelivr.
