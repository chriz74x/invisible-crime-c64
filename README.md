# Invisible Crime — from Amiga to Commodore 64

**[Invisible Crime — The Making Of](https://chriz74x.github.io/invisible-crime-c64/)** · Explore the conversion in 28 chapters, with side-by-side comparisons, interactive tools and a timeline of 415 builds and studies.

A PAL C64 conversion of the *Invisible Crime* import intro (International Karate +, 1988): waves of 19 or 35 balls, faces and bananas, a hires scroller moving between two blue lines, a moving globe, a diamond of light, a starfield and a lit logo.

![Invisible Crime running on the C64](screenshot.png)

## Releases

Both editions were released on 29 December 2026 by @chrzx74 (X).

| Release | Machine | Run with VICE |
|---|---|---|
| Stock | C64 PAL + 1541 | `x64sc -pal -autostart releases/stock/IC_STOCK.d64` |
| REU | C64 PAL + 16 MB REU | `x64sc -reu -reusize 16384 -reuimage releases/reu/IC_REU.reu -autostart releases/reu/IC_REU.prg` |

### REU update — 31 December 2026

Reduced the size of the diamond-shaped raster effect from 144 to 96 pixels, matching the stock C64 version and bringing its proportions closer to the original Amiga demo.

The REU version retains pixel-accurate masking behind the BOBs.

All other effects remain unchanged.

## Source

`stock/` and `reu/` hold the complete source of each release. To build (requires ACME, Python 3 with `py65`, and `c1541` from VICE):

    sh stock/build.sh
    sh reu/build.sh

Each script rebuilds its release and checks that it is identical to the published one. Disk loading uses Krill's loader.

## Short history

The goal was to convert the Amiga intro to the C64. It took 48 days, from 11 November to 29 December 2026. Several AIs were used, among them Grok, Claude (including Opus), Gemini, Sol and Astra. Many solutions were tried along the way: some were kept, others were discarded or later replaced by better ones. The counts and the list are below.

## How many trials

Distinct files by content: identical copies are counted once.

| What | Count |
|---|---|
| Disk and cartridge images | 202 |
| Test programs (PRG) | 412 |
| Raster timing micro-tests | 261 |
| **Total** | **875** |

## Technical trials

65 approaches across both editions. 28 were approved, including some later replaced, and 37 were discarded.

### Objects
| Trial | Result |
|---|---|
| Sprite multiplexer, 16 objects | Discarded |
| 8 sprites without multiplexing | Discarded |
| Native DYCP | Discarded |
| Glyph, masked-sprite and hybrid layouts (study) | Discarded |
| Character renderer with opacity masks | Approved |
| Single generic renderer | Discarded |
| Reuse of identical object groups | Discarded |
| Specialised renderers with a dispatcher | Approved, later replaced |
| Separate renderer for the flat rows only | Discarded |
| Early optimisation of the shape changes | Approved, later replaced |
| Persistent character field (Arsenic style) | Discarded |
| Generated drawing code (two attempts) | Discarded |
| Shift the columns and draw only the new one | Approved |
| Ball strips kept in RAM | Approved |
| Mirrored rows and pairs for 35 objects | Approved |
| Next shape prepared in the free character set | Approved |
| Ball/banana morphing, stock | Discarded |
| Ball/banana morphing, REU | Approved |

### Scroller band
| Trial | Result |
|---|---|
| Seven expanded sprites | Discarded |
| Pseudo-hires: multicolour sprites with character mask | Discarded |
| FLD instead of early badline | Discarded |
| Row counter reset without character fetch | Discarded |
| Precomputed join rows | Discarded |
| Fully precomputed hires band | Discarded |
| Forced badline, hires characters | Approved |
| Line crunch under the band | Approved |
| Second forced badline instead of crunch | Discarded |
| Join rows with 7 sprites | Discarded |
| Idle byte fill under the band | Discarded |
| Join rows with pre-shifted font | Approved |
| Copy of distinct glyphs only | Discarded |
| Interruptible copy | Discarded |
| Double-buffered join | Discarded |
| Blue lines from background colour | Approved |
| Blue line from sprites (3 of 8 phases) | Approved |
| Blue line in the side border | Discarded |
| Music at the start of the frame interrupt | Discarded |
| Music played after the band, can be interrupted by the raster effects | Approved |

### Globe
| Trial | Result |
|---|---|
| Static globe with its own join, 8 heights | Discarded |
| Globe in characters | Discarded |
| Fixed globe without conflict handling | Discarded |
| Globe switched off near the band | Discarded |
| Fixed globe, no cut | Discarded |
| Hires over multicolour sprites, cut where they meet the band | Approved |
| Unrolled CPU copy (stock) | Approved |
| DMA copy (REU) | Approved |

### Diamond, stars, logo, reflection
| Trial | Result |
|---|---|
| Three dithered hires sprites | Discarded |
| Five multicolour sprites alternating every frame | Discarded |
| Four sprites with holes around objects (REU) | Approved |
| Two multicolour sprites (stock) | Approved |
| One multiplexed star sprite | Approved |
| Static logo in the lower border | Discarded |
| Logo with raster light (stock) | Approved |
| Solid logo letters | Discarded |
| Dot pattern from the ghost byte | Approved |
| Reflection in straight columns | Discarded |
| Reflection with object silhouettes (REU) | Approved |
| Reflection seam: fixed byte, restarts, earlier pause | Discarded |
| Reflection on alternate lines | Approved |

### Storage and memory
| Trial | Result |
|---|---|
| Krill loader, 1541 | Approved |
| EasyFlash cartridge | Discarded |
| REU 512 KB | Approved, later replaced |
| REU 1, 2 and 8 MB | Approved, later replaced |
| REU 16 MB | Approved |
| Third character buffer (stock) | Discarded |
