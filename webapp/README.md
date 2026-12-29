# Dress pattern studio (web app)

A static web app in this repository. It draws the pattern pieces of the four dresses for the three chart sizes or for a child's own measurements, and projects any piece at 1:1 onto a cutting table.

## Run it

1. Serve the repository root (the app reads `../dressgen/*.py`):

```
python -m http.server 8000
```

2. Open `http://localhost:8000/webapp/`.

On GitHub Pages (repository settings, Pages, source = main branch, root), the app is at `https://<user>.github.io/<repo>/webapp/`.

## Use it

- **Chart sizes (110, 122, 152):** load at once from `webapp/data/`.
- **Own measurements:** the first run loads Pyodide (Python in the browser) and the `numpy` and `shapely` packages from the Pyodide CDN, about 20 MB, then drafts in under a second. The pattern code is the same `dressgen` package that builds the booklets. To use another Pyodide copy, open `index.html?pyodide=<url of pyodide.js>`.
- **Checks:** huipil neck over the head, gorset straps inside the blouse shoulder, hem clearance at least 15 cm, ribbon length. A failed check is shown in red.
- **Downloads:** each piece or the whole set as SVG at true size (1 unit = 1 cm, width in mm, with a 10 cm test square); embroidery transfers for the size.

## Projector mode

1. Fix the projector above the table, pointing down.
2. Open the projector and press **Calibrate**. Drag the four corners until the yellow rectangle measures 40 x 30 cm on the table (or enter the size of your reference). Check the 10 cm grid and the 20 cm red line with a ruler; enter the measured length to correct the scale. Save.
3. Choose a piece. **Fit** centres it. **Rotate** and **Mirror** (for the second piece of a pair). Arrow keys move it 1 cm (Shift: 10 cm).
4. A piece larger than the calibrated area: press **Sections**. Each section shares 3 cm with the next. Chalk the yellow 10 cm crosses on the fabric to line up the next section.

Keys: R rotate, M mirror, F fit, T sections, N/B next/previous section, PageDown/PageUp next/previous piece, G grid, L labels, S sewing line, P placement, + and − line width, I invert, C calibrate, Esc close.

Only keystone (four-corner) distortion is corrected. Check the grid near the edges of the area; lens distortion can add a few millimetres there.

## Files

- `index.html`, `app.js`, `style.css`: the app.
- `geometry.js`: homography (table cm to screen px) and view transforms; tested by `tests/geometry_test.js`.
- `data/`: precomputed chart sizes and `meta.json` (written by `python -m dressgen.web`).
