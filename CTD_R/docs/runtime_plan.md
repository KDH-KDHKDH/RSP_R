# CTD_R Runtime Plan

- Always keep runtime support minimal.
- Always provide file logging for graph-backed runs.
- Always keep checkpoint and resume available for long Sioux-style runs.
- Never make runtime support the center of the template.

Current runtime pieces:

- `RunLogger`
- `CheckpointRecorder`
- `RuntimeSession`
