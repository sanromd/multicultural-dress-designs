---
name: folk-embroidery-charting
description: Design and chart folk embroidery (Polish Łowicz/Kraków, Mexican Tehuana/poblana, Argentine guarda pampa/randa/ceibo and others) as vector motifs, counted charts, transfer drawings and machine files with dressgen. Use when creating or reviewing embroidery for a garment.
---

# Folk embroidery charting

## Principles (authenticity)
- Start from documented conventions, then draw original motifs. Write the source in `Motif.source` and the booklet.
- Respect each tradition's structure:
  - Łowicz late period: large flowers in flat satin, shaded in tonal bands dark (centre) → light (edge); leaves split along the midrib in two greens. Earlier: tiny geometric cross stitch (polskie szycie), then small floral cross stitch (ruskie szycie).
  - Kraków: gorsets with sequins/beads, sawtooth ribbons, covered buttons, folded tabs; white openwork (eyelet) on aprons and skirts.
  - Tehuana (Isthmus): dense large cabbage roses and leaves on dark velvet; chain stitch (hand or machine 'cadenilla'), silk/perlé/mercerised cotton; white starched lace holán.
  - China poblana: bead bands (geometric + floral) on a white blouse; sequinned skirt.
  - Guarda pampa: stepped diamonds/crosses, cream on dark, thin red edge lines (woven ikat on ponchos; chart as counted stitch).
  - Randa (Tucumán): needle lace on knotted mesh; prefer commissioning from El Cercado randeras. The chart here is a filet simplification.
- Botanical motifs must look like the plant: ceibo = boat-shaped standard petal, small keel, bell calyx, trifoliate leaves, crimson.

## Tools
- `dressgen/embroidery.py`: primitives (`petal`, `scallop_circle`, `shaded_leaf`, `bud`), flowers (`lowicz_rose`, `ceibo_flower`, `ceibo_spray`, `dahlia`, `cempasuchil`, `poppy`, `cornflower`, `tehuana_rose`, `tehuana_leaf`), renderers (`preview_svg`, `transfer_svg`, `thread_table`).
- `dressgen/charts.py`: counted charts (`guarda_pampa`, `poblana_band`, `randa_collar_chart`), `chart_svg`, `chart_to_machine` (DST/PES via pyembroidery), cut-work appliqué (`cutwork_flag`, `cutwork_svg`).
- `dressgen/compositions.py`: placed compositions per garment.

## Workflow
1. Sketch the composition at 1:1 mm for the base size. Keep density true to the tradition.
2. Render the preview on the real ground colour; zoom in (scale 8). Compare with the reference photo side by side. Fix shapes, density, colour order.
3. Export transfer (numbered areas + key) and thread table. DMC codes in `THREADS` are recalled: confirm on a DMC card.
4. Only counted charts get machine files automatically. Satin/chain flowers need a human digitiser for machine work.

## Second-pass tools (29 Dec 2026)
- Render stitch-level previews with `dressgen/stitchart.py` (satin, radial Łowicz bands, long-and-short, chain rows, stem, knots, cross, darn). A flat colour fill is not an embroidery preview.
- Place every motif with `dressgen/placement.py`. Check the 1.2 cm margin inside the seam line for every size. Record the scale per size.
- Mark satin direction on transfers. Split satin areas longer than 8 mm (recalled practice).
- A band over a circle-skirt seam must be cut and drawn on the curve (`compositions.warp_to_arc`, `garments.ring_band`).
