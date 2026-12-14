# Signal K Server Case

3D-printable, wall-mountable enclosure for a marine Signal K server built from:

- Raspberry Pi 5 with Active Cooler
- Pimoroni NVMe Base (mounted underneath, 6.5 mm standoffs, short SSD)
- OpenMarine MacArthur HAT with power module and IMU (19.9 mm standoffs)

| Connector panel (left side) | Vents and wall-mount flanges |
|---|---|
| ![Left-side connector panel](images/case_left.png) | ![Isometric view](images/case_iso.png) |

Stack envelope: 103 x 69 x 53.5 mm. Case: 125 x 110 x 63 mm (+2.5 mm lid),
153 mm long including wall-mount flanges.

## Orientation

Installed with the Ethernet / 4x USB end at the **bottom**, lid facing out.

- **Bottom end:** Ethernet + USB opening
- **Left side:** connector panel: NMEA 2000 (15.75 mm), power (11.5 mm),
  2x NMEA 0183 (15.75 mm), SD card extension (20.5 mm)
- **Right side:** intake vents; **lid:** exhaust vents over the stack
- **Base:** slotted M2.5 holes for the NVMe Base standoffs; 4 wall-mount flanges
  (4.5 mm slotted holes for M4 / #8 screws)
- **Lid:** 4x countersunk M3 screws into M3 heat-set inserts (4.0 mm x 8 mm)

## Files

| File | Purpose |
|---|---|
| `case.py` | Parametric generator (run inside FreeCAD) |
| `signalk_case.FCStd` | FreeCAD model |
| `case_body.stl` / `case_lid.stl` | Print files (lid pre-flipped) |
| `case_body.step` / `case_lid.step` | CAD exchange |

Regenerate after editing parameters at the top of `case.py`, from the FreeCAD Python console:

```python
exec(open("/path/to/case.py").read())
```

(`OUT_DIR` in `case.py` sets where exports are written.)

## Printing

PETG-CF on a Flashforge, hardened nozzle (0.6 mm recommended), 4 perimeters, no supports.
Print the body base-down and the lid top-down. Panel holes may need 0.1-0.2 mm reaming;
a test strip of the left wall is worthwhile first.

## Assumptions to verify

Pi mounting-hole positions are estimated (ports protrude 2 mm, Pi centred in 69 mm width);
the floor holes are slotted +/-3 mm to allow for this.

## License

[MIT](LICENSE)
