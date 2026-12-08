# Frontend design brief

The approved findings dashboard is the first screen for panelists at the defense. The researcher signs in to the restricted deployment before presenting. Researcher tools have their own workspace. School branding is an open decision, so the prototype can use the study name as its identity while that decision is pending.

## First viewport

- Put the dashboard title, dataset reference, and approval date above the findings. In the test deployment, place **Mock data** where it stays visible during the walkthrough.
- Place the program selector above the comparison it changes. Keep the selected program and its valid-response count next to the numbers being read.
- Lead with the valid-response count, study-hours summary, and either group distribution or a plain-language inconclusive result. Show distribution labels and units on the chart, with a nearby data table.
- Place the supporting study-habit distributions and model metrics below the first findings. Keep export near the report controls. The approved report and the researcher workspace use the same component vocabulary.

## Researcher workflow

The workspace makes the next available action clear. An import review leads with accepted and excluded row counts, followed by issues with row numbers, reasons and corrective actions. The analysis review shows candidate metrics and group sizes before approval. The currently approved report remains available throughout a replacement review.

## States and verification

Have a visible state for the first import, invalid file, row exclusions, analysis in progress, failed analysis, no approved report, inconclusive groups and protected breakdowns. Suppressed chart values use text and a distinct non-numeric state. Keep labels visible, let users complete each form with the keyboard, and place focus where an error or result needs attention. Respect reduced-motion preferences. Review the design at a projected desktop size and at a phone-width viewport, including the program filter and chart tables.

## Design review

Confirm the visual direction before starting frontend implementation. Capture the selected palette, type scale, spacing, chart styling and component states in `DESIGN.md`. Use the [page fixtures](fixtures/pages.json) for the design review and the first implementation pass. The backend can proceed with the [shared contract](frontend-backend-contract.md) while the design is being reviewed.
