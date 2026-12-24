# The Immortal

A 3D fighting game that runs in the browser. Mokina and Corky storm the evil castle of Evergreen Parque to save Christmas.

**Play locally:** double-click `index.html`. No install and no internet needed.

**Play online:** in the GitHub repo, open Settings > Pages, choose "Deploy from a branch", then `main` and `/ (root)`.

## The run

1. **Battle 1:** Chimichanga Peludo, on 95th Street
2. **Battle 2:** Oman, at the castle gates. Beat him and he transforms into Oman el Eterno
3. **Final Battle:** El Skelepepino, in his throne room

You get one extra chance for the whole run. Lose again and the game locks until the tab is closed. Change this in `js/config.js`, along with difficulty and volume.

## Controls

| Key | Move |
| --- | --- |
| A / D or arrows | Walk. Hold away from the enemy to block |
| W / S | Jump / crouch |
| Space | Block |
| J, K, L | Punch, heavy hit, sword or dumpster slam |
| U | Sword beam or garbage bag |
| I | Mustache charge or wheelie |
| O | Super, when the yellow bar is full |
| Esc, M | Pause, mute |

Hits chain in this order: J, J, K, L, U or I, O. Gamepads work too.

**iPhone, iPad and Android:** open the online version and turn the device sideways. Touch buttons appear by themselves. On an iPhone, Share > Add to Home Screen gives you the game in full screen. Needs iOS 16.4 or later.

## Files

- `source/*.glb` are the Blender models (File > Import > glTF 2.0 opens them in Blender)
- `assets/models/*.js` are the packed copies the game loads
- `tools/` rebuilds the models: `blender -b -P tools/build_heroes.py -- mokina corky truck items`, and likewise `build_villains.py -- chimichanga oman oman2 pepino` and `build_stages.py -- street gate throne`
- `js/fighters.js` holds every move, its damage and its timing
