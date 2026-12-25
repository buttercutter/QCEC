import gdstk
import numpy as np

INPUT_GDS = "./QCEC_sg13g2.gds"
OUTPUT_GDS = "./QCEC_sg13g2_ports_fixed.gds"

# (layer, x1, y1, x2, y2) in micrometers (snapped to 0.1 um grid)
PORTS = [
    (201, 126.0, 181.9, 131.0, 191.0),  # P1: L1 Drain Left  (full width of TopMetal2 arm)
    (202, 164.0, 181.9, 169.0, 191.0),  # P2: L1 Drain Right (full width of TopMetal2 arm)
    (203, 143.0, 232.0, 152.0, 241.0),  # P3: L1 VDD Tap      (TopMetal2 top-center)
    (204, 116.0, 165.0, 125.0, 174.0),  # P4: L2 Gate Left    (TopMetal1 inner end)
    (205, 170.0, 165.0, 179.0, 174.0),  # P5: L2 Gate Right   (TopMetal1 inner end)
    (206, 131.0, 145.4, 136.4, 150.8),  # P6: LT Source Left  (TopMetal1 left prong)
    (207, 158.6, 145.4, 164.0, 150.8),  # P7: LT Source Right (TopMetal1 right prong)
    (208, 144.8, 132.0, 150.2, 137.4),  # P8: LT VSS Tap      (TopMetal1 middle prong)
]

lib = gdstk.read_gds(INPUT_GDS)
cell = lib.top_level()[0]

# 1. Snap metal/via polygons to 0.1 um grid and group by (layer, datatype)
by_layer = {}
for poly in cell.polygons:
    pts = np.round(poly.points, 1)
    key = (poly.layer, poly.datatype)
    by_layer.setdefault(key, []).append(
        gdstk.Polygon(pts, layer=poly.layer, datatype=poly.datatype)
    )

out_lib = gdstk.Library(unit=1e-6, precision=1e-9)
out_cell = out_lib.new_cell("QCEC")

# 2. Boolean-merge per layer and fracture keyhole/complex polygons
for (layer, datatype), polys in by_layer.items():
    merged = gdstk.boolean(polys, [], "or", layer=layer, datatype=datatype)
    for poly in merged:
        for piece in poly.fracture(max_points=16, precision=1e-3):
            out_cell.add(piece)

# 3. Add all 8 port marker rectangles
for layer, x1, y1, x2, y2 in PORTS:
    out_cell.add(gdstk.rectangle((x1, y1), (x2, y2), layer=layer, datatype=0))

# Add SUBGND reference plane on layer 250 (covers the full QCEC footprint)
out_cell.add(gdstk.rectangle((0.0, 0.0), (300.0, 270.0), layer=250, datatype=0))

out_lib.write_gds(OUTPUT_GDS)
print(f"Wrote {OUTPUT_GDS} ({len(out_cell.polygons)} polygons)")

