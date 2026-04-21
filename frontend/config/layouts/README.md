# Frontend Layout Configs

`frontend/config/layouts/` stores optional manual node layouts for the result explorer.

Current maintained maps use `auto_seeded` layout generation directly from their graph structure, so no explicit layout files are required yet.

When a map config switches to `layout.type = manual`, place one JSON file here.

Expected manual layout shape:

```json
{
  "1": { "x": 0.12, "y": 0.34 },
  "2": { "x": 0.20, "y": 0.40 }
}
```

Rules:

- node ids are strings in JSON and 1-based externally
- coordinates must already be normalized to `0.0 .. 1.0`
- every node in the selected graph should have a coordinate
