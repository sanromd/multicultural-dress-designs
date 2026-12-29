# Prompt template for illustration-style dress renders

Use this template to ask Claude (or an image model directly) for renders in the style of docs/references/style/. The per-dress prompts in designs/<dress>/render_prompts.md were written from it.

## What to ask Claude

```text
Make fashion-plate illustrations of <dress> for size 110, in the style of the images in docs/references/style/: hand-painted watercolour and gouache, realistic child, visible fabric weave, embroidery drawn stitch by stitch, plain white background. I want three images: front, back, and a top-down twirl with the skirt fanned out. Use an image-generation model, not Blender. Describe every garment piece, colour, trim and embroidery placement exactly as the booklet specifies. Show me the prompts and the credit cost before you generate.
```

## Image prompt skeleton

Fill each slot from the booklet. Keep the slots in this order, because image models give more weight to early text.

```text
[STYLE] Hand-painted watercolour and gouache fashion illustration, the look of a museum costume plate: soft natural daylight from the upper left, gentle shading, fine pencil under-drawing at the edges, visible fabric weave and texture, embroidery drawn stitch by stitch, plain pure white background, full figure head to toe, centred, no text, no logo, no frame.
[CHILD] A 4-year-old girl, 110 cm tall, slim and athletic, child proportions (head about one fifth of her height), olive skin, brown eyes, brown hair, natural smile, no make-up, no jewellery, brown leather Mary Jane shoes.
[HAIR] Hairstyle and headpiece; ribbons no longer than 35 cm.
[OUTFIT] "Outfit, exactly these pieces and nothing else." Then one numbered item per garment: fabric and fibre, colour name with hex, cut (neckline, sleeve, length relative to the knee), trims, and each embroidery motif with its size in cm, its position on the garment, its stitch and its colours.
[VIEW] Front: facing the viewer, one hand lifting the skirt edge. Back: facing away, list what shows at the back (buttons, knot, ribbons, embroidery or none). Twirl: from directly above, arms out; say whether the skirt opens into a flat disc (circle skirt) or a bell (gathered or gored skirt).
[AVOID] Adult body or face, make-up, jewellery, neck cords, sequins, synthetic sheen, extra garments, text, watermark, cropped feet, extra fingers.
```

## Rules that make the result usable

- Name every piece and say "exactly these pieces and nothing else", because models add aprons, shawls and jewellery.
- Give positions in body terms (centre front, upper sleeve, 5 cm above the hem), because models move motifs to wherever looks good.
- Say what the skirt physically does in a twirl: a circle skirt makes a flat disc, a gathered skirt makes a bell.
- Attach a style reference and the technical flat if the tool accepts reference images.
- Compare each image with the flats and the embroidery colour sheets, and regenerate when a piece or a motif is wrong.
