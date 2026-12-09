# Publish approved report snapshots

The dashboard reads an immutable aggregate snapshot created on explicit researcher approval. The approval transaction stores the snapshot and switches the current report together. Reading directly from the newest analysis would let a new upload, failed run or unreviewed disclosure change the dashboard.

Charts, tables and exports read the same snapshot and apply its approved disclosure decisions. A new analysis leaves the previous report available until the researcher approves the replacement.
