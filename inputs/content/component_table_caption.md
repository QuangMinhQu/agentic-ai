# Table and Caption Component Fixture

## Purpose

This fixture tests a rectangular table followed by a visible caption. The data is illustrative and
does not report a real benchmark.

| Pipeline stage | Input | Expected output |
|---|---|---|
| Acquisition | Camera frame | Image sample |
| Preparation | Image sample | Normalized tensor |
| Inference | Normalized tensor | Predicted class |

*Table 1. A three-stage computer-vision pipeline used to test table and visible-caption placement.*

The caption must be visually distinct from the table body and must not be replaced solely by the
accessibility `table.caption` property.
