# nxnative NUNS4

Unofficial native iOS build of **Naruto Shippuden: Ultimate Ninja Storm 4 – Road to Boruto** using the upstream nxnative runtime, not an emulator.

This branch is based on upstream commit `2589dfc532216fec05c87fef06540e4f92bd4ff4`. The registered Storm 4 profile, dual NVN/OpenGL rendering support, and 60 FPS patch are retained unchanged.

## Build

Use an Apple Silicon Mac or a compatible private macOS build runner with the Xcode 27.2 and Metal toolchain and dependencies described in the [upstream README](../README.md).

Provide your own Switch base game and update 1.1.0 (v65536), title ID `01003F800CF5C000`, as a game directory. For encrypted packages supply your own keys:

```sh
python3 scripts/build_nuns4.py /path/to/game -k /path/to/prod.keys -o nxnative-NUNS4.ipa
```

For a decrypted dump, omit `-k`. The wrapper pins the known update, includes the RomFS, enables the FPS overlay and checks the IPA's bundle identity and executable before publishing the file locally. It refuses to overwrite an existing output. The IPA is unsigned. Keep game data, keys, and generated IPAs private; do not commit or publish them.

## Compatibility

- Upstream reports Mac M4 Pro offline VS Battle at approximately 59 FPS.
- Upstream has packaged an IPA, but has not validated gameplay on a physical iPhone.
- iPhone 13 / A15 is outside upstream's supported hardware due to BC texture compatibility. This branch does not claim to implement BC conversion or A15 support.
- Story mode, other battle modes, touch controls, memory consumption and graphics must be tested on actual iOS devices.

See the [upstream game-specific notes](../dm/games/01003F800CF5C000/README.md) for memory, rendering and patch details.

The nxnative project is MIT-licensed; game assets and the game itself remain the property of their respective owners.
