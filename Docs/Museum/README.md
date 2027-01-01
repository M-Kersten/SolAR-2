# SolAR in a museum

Ten ways to let visitors play in a public space, asked for on 29 December 2026. **Nothing here is chosen, built or tested.** The user feels that only VR really has the magic, so the advice starts from there.

- **The page:** `index.html`, with all ten next to each other: what is strong, what is weak and what it stands in.
- **The advice:** the lookout deck with headsets, the kiosk with a screen for the queue, a viewer without straps, and a paper passport.
- **To test first, without building anything:** hold a Quest against your face without the strap for two minutes, and let two people help a player who they can only see on the TV.
- **The numbers of visitors an hour and the circles are estimates**, not measured.
- **Age:** Meta says that [children under 10 cannot use a Quest](https://www.meta.com/quest/parent-info/).

## Making the pictures again

`source/scenes.py` has one function for each scene, `source/hall.py` the visitors, the telescope, the viewer and the light. They use the models and paintings of the game, and `Docs/Shop/source/cast.py` for the characters.

```bash
PART=.4 SAMPLES=16 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Docs/Museum/source/scenes.py -- /tmp/look corner
```

Leave out `PART` and `SAMPLES` for the real size. Without a name it makes all eleven.
