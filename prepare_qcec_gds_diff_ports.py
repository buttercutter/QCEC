import gdstk
import numpy as np

INPUT_GDS = "./QCEC_sg13g2.gds"
OUTPUT_GDS = "./QCEC_sg13g2_diff_ports.gds"

# In-plane differential ports (layer, x1, y1, x2, y2) bridging left-to-right across each gap
# NOTE: Open in KLayout to verify 201 bridges L1's left/right TopMetal2 arms without touching the crossover
PORTS = [
    (201, 131.0, 181.9, 154.8, 186.0),  # P1: L1 Drain diff (clear of TopVia2)
    (202, 123.0, 165.0, 172.0, 174.0),  # P2: L2 Gate diff   (touches both TopMetal1 ends)
    (203, 135.5, 145.4, 159.5, 150.8),  # P3: LT Source diff (touches both TopMetal1 prongs)
]

lib = gdstk.read_gds(INPUT_GDS)
cell = lib.top_level()[0]

# 1. Snap metal/via polygons to 0.1 um grid and group by (layer, datatype)
by_layer = {}
SCALE = 0.50  # Shrinks L by ~2x, cuts substrate footprint by 4x, pushes SRF > 100 GHz
for poly in cell.polygons:
    pts = np.round(poly.points * SCALE, 1)
    key = (poly.layer, poly.datatype)
    by_layer.setdefault(key, []).append(
        gdstk.Polygon(pts, layer=poly.layer, datatype=poly.datatype)
    )


out_lib = gdstk.Library(unit=1e-6, precision=1e-9)
out_cell = out_lib.new_cell("QCEC")

# Widen Traces & Offset L1
# BLOAT_UM = 1.0      # +1.0 um per edge (+2.0 um total width)
# L1_SHIFT_Y = 6.0    # Shift L1 (TopMetal2) outer loops up by 6 um to lower |k12|

# # Keep-out box around the center crossover & vias (in scaled coordinates)
# crossover_box = gdstk.rectangle((60.0, 82.0), (88.0, 102.0))

# for (layer, datatype), polys in by_layer.items():
#     merged = gdstk.boolean(polys, [], "or", layer=layer, datatype=datatype)
#     if layer in (126, 134):
#         # Widen only outside the center crossover so the crossover gap never shorts
#         outer = gdstk.boolean(merged, [crossover_box], "not", layer=layer)
#         inner = gdstk.boolean(merged, [crossover_box], "and", layer=layer)
#         outer_wide = gdstk.offset(outer, BLOAT_UM, layer=layer, datatype=datatype)
#         if layer == 134:
#             for p in outer_wide:
#                 p.translate(0.0, L1_SHIFT_Y)
#         merged = gdstk.boolean(outer_wide + inner, [], "or", layer=layer, datatype=datatype)
#     for poly in merged:
#         for piece in poly.fracture(max_points=16, precision=1e-3):
#             out_cell.add(piece)


# 2. Boolean-merge per layer and fracture keyhole/complex polygons
for (layer, datatype), polys in by_layer.items():
    merged = gdstk.boolean(polys, [], "or", layer=layer, datatype=datatype)
    for poly in merged:
        for piece in poly.fracture(max_points=16, precision=1e-3):
            out_cell.add(piece)

# 3. Auto-compute exact flush in-plane differential ports (0 gap, 0 via overlap)
# (port_layer, target_metal_layer, x1, y1, x2, y2) — wide strip spanning both terminals
PORT_STRIPS = [
    (201, 134, 125.0, 182.5, 165.0, 186.5, 0.0),  # P1: L1 Drain diff  (flush, clear of vias)
    (202, 126, 115.0, 167.0, 180.0, 173.0, 1.5),  # P2: L2 Gate diff   (+1.5 um each end)
    (203, 126, 130.0, 143.0, 165.0, 148.0, 1.5),  # P3: LT Source diff (+1.5 um each end)
]

metal_polys = {
    126: [p for p in out_cell.polygons if p.layer == 126],
    134: [p for p in out_cell.polygons if p.layer == 134],
}

for layer, m_layer, x1, y1, x2, y2, ext in PORT_STRIPS:
    strip = gdstk.rectangle((x1 * SCALE, y1 * SCALE), (x2 * SCALE, y2 * SCALE))
    gaps = gdstk.boolean([strip], metal_polys[m_layer], "not", layer=layer, datatype=0)
    gap = min(gaps, key=lambda p: abs(0.5 * (p.bounding_box()[0][0] + p.bounding_box()[1][0]) - 147.5 * SCALE))
    (gx1, gy1), (gx2, gy2) = gap.bounding_box()
    ext_s = ext * SCALE
    print(f"Port {layer} (L{m_layer}): ({gx1 - ext_s:.2f}, {gy1:.2f}) -> ({gx2 + ext_s:.2f}, {gy2:.2f})")
    out_cell.add(gdstk.rectangle((gx1 - ext_s, gy1), (gx2 + ext_s, gy2), layer=layer, datatype=0))

out_lib.write_gds(OUTPUT_GDS)
print(f"Wrote {OUTPUT_GDS} ({len(out_cell.polygons)} polygons)")

