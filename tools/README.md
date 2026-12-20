# tools

## make_singer.py: the 3D singer "Johan"

`make_singer.py` builds Johan, the singing character on the Sing pad, with Blender's Python API and saves it as `assets/singer.glb`.

Run it from the repo folder with Blender 4.x or newer:

```
blender --background --python tools/make_singer.py
```

If `blender` isn't on your PATH, use the full path to `blender.exe` (for example the one in `%LOCALAPPDATA%\Blender Launcher\stable\...`).

Options go after `--`:

```
blender --background --python tools/make_singer.py -- --no-previews   # skip the preview renders
blender --background --python tools/make_singer.py -- --detail 1      # lighter mesh
```

It prints the file size. If the model is over 1.5 MB it rebuilds itself with a lighter mesh. Preview renders of every mouth shape go in `tools/previews/`. That folder is git-ignored, so look at the renders after each change.

### What to tweak (all at the top of the script)

- **Colors:** `SKIN` (the ball), plus the mouth colors `LIP_FLESH`, `GUM`, `THROAT`, `TONGUE_TIP`, `TONGUE_BACK` and `TOOTH`.
- **Mouth shapes:** `MOUTHS` sets the half width, half height, jaw drop and smile of each shape key, in radians on the ball.
- **Eyes:** `EYE_YAW`, `EYE_PITCH` and `EYE_R`. (`build_lids` / `build_brows` are still in the script, switched off. Add them back in `build()` to get eyelids with a `blink` key and brows with a `brows_up` key; the app uses those keys automatically when they're there.)
- **Teeth:** `UPPER` / `LOWER` list the angles around the mouth where each tooth sits.
- **Tongue:** `TONGUE_LEN` (how far it hangs below the lip) and `TONGUE_W` (how wide it is).

### What the app expects in the .glb

The app looks these up by name, so keep them if you change the model:

- Shape keys: `mouth_ooh`, `mouth_oh`, `mouth_aah`, `mouth_eh`, `mouth_ee`, `mouth_closed` (`blink` and `brows_up` are optional)
- Bones: `body` (bounces on the beat) and `head` (tilts up for high notes, wobbles with vibrato)

After you change the model, bump `CACHE` in `sw.js` so phones that use the app offline get the new file.

## 2D Johan: assets/johan-sprites.png

The "2D Johan" mode (press the 3D/2D Johan button on the Johan Sing tab) animates the pixel sprite sheet `assets/johan-sprites.png`. Each frame is 32×32, three frames per row, read left to right and top to bottom. The app plays the first 10 frames as a loop. To change him, edit the PNG and keep that grid. If you add or remove frames, change `n` in the `J2` object in `index.html`. Bump `CACHE` in `sw.js` after changing it.
