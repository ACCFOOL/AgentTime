# Metric Definitions

All glycemic-range metrics are computed on the episode CGM trace, including the reset sample plus subsequent step outputs:

- **TIR 70–180**: `70 <= CGM <= 180`
- **TBR <70**: `CGM < 70`
- **TBR <54**: `CGM < 54`
- **TAR >180**: `CGM > 180`
- **TAR >250**: `CGM > 250`
- **CV%**: `100 * std(CGM) / mean(CGM)`

Catastrophic low-glucose failure is computed from the underlying BG trace, not the public observation.
