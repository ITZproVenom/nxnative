# NUNS4 legacy device bring-up

Target iPhone 11 (A13) and later, but do not claim support until verified on hardware.

The decoder and its original third-party license are restored from upstream removal commit 14fbcf9c37fe1b4a37317f27da7b291487c5e97a. This is a standalone foundation, NOT an integrated compatibility renderer. It decodes BC1–7 to uncompressed pixels, not ASTC. The hardware guards remain in place to avoid a crash loop.

- A14–A16: integrate texture allocation, upload, copy, aliasing, readback and view semantics; preserve linear/sRGB and signed/HDR formats. Add a memory-efficient ASTC encoding/cache path where suitable. BC6H requires HDR-capable storage, and signed formats need correct signed semantics. Never silently reinterpret raw compressed bytes.
- A13: additionally implement a classic Metal gameplay backend. Current classic-only mode is shader capture without presentation. Apple's Metal 4 requires A14 or later.
- All legacy devices: test both NVN combat and GL UI, memory pressure, menus, controls, save/resume, multiple battles, and device thermal behavior. No frame rate guarantees.

Standalone test from repository root:
```sh
cc -std=c11 -O2 dm/gfx/tex/nvn_bcdec.c dm/gfx/tex/tests/t_nuns4_bcdec.c -o /tmp/t_nuns4_bcdec
/tmp/t_nuns4_bcdec
```

An env file can tune performance but cannot create a missing renderer or texture codec.
