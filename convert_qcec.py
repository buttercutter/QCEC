import gdstk

SCALE = 25.4  # 1 mil = 25.4 um
LAYER_MAP = {
    (3, 0): (134, 0),  # TopMetal2 (3 um thick)
    (2, 0): (126, 0),  # TopMetal1 (2 um thick)
    (1, 0): (133, 0),  # TopVia2
    # (0, 0) omitted: 54 duplicate via-region polygons
}

src = gdstk.read_gds("QCEC.gds")
dst = gdstk.Library(unit=1e-6, precision=1e-9)

for cell in src.cells:
    new_cell = dst.new_cell(cell.name)
    for poly in cell.polygons:
        key = (poly.layer, poly.datatype)
        if key in LAYER_MAP:
            new_poly = poly.copy()
            new_poly.scale(SCALE)
            new_poly.layer, new_poly.datatype = LAYER_MAP[key]
            new_cell.add(new_poly)

dst.write_gds("QCEC_sg13g2.gds")
print("Wrote QCEC_sg13g2.gds successfully.")

