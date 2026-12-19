# What may be claimed about a part

- Never claim slicing, physical fit or load tests that were not actually performed. A watertight
  mesh, a matching volume or a nice render proves geometry only.
- Printer fit: check the part footprint against the real build area (see AGENTS.md) plus
  brim/skirt and any reserved/purge area, not just nominal volume.
- Standard interfaces (Gridfinity, SKADIS, threads, rack rails): a modelled interface is
  "compatible" only after a printed coupon has been tested by the user. Until then, say "matches
  the published dimensions, fit untested".
- A standard-foot proxy proves only the modelled interface; a loaded holder still needs the real
  item dimensions (cards, brackets, overhangs). Read designer notes/reviews when advertised dense
  storage assumes unusually thin items.
- Electronics organizers in ordinary PLA/PETG are **not ESD-safe**. Prefer generously spaced lanes
  for cards in shielding bags when PCB models are unknown; never claim universal avoidance of
  gold-pad contact or full-height-bracket fit. Offer a small lane coupon.
- Wall-mounted and load-bearing parts are structural prototypes until tested: meshes do not
  validate load paths, joints, fasteners, creep or adhesion. Never invent tape load ratings,
  wall-surface compatibility or damage-free removal; point to the manufacturer's data and
  substrate tests.
