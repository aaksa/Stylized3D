# Renoise and MAGI-2: calls, limits, costs

Renoise is used through its MCP server (`mcp__renoise__*`). If a tool is deferred, load it with ToolSearch first.

## Limits (December 2026; check them with `list_models` when in doubt)
- **Model:** `magi-2`. Output is always 1080p. Ratios: 9:16, 16:9, 1:1, 3:4, 4:3 and 21:9. Duration is 4–30 s, in
  whole seconds.
- **References:** up to 10 images and up to 5 videos (2–30 s each, 30 s in total). This method sends only images.
- **Audio** is always generated. The film drops it.
- **Cost:** about 11 credits a second (a 7 s clip is 77, 14 s is 154). The queue takes 6–15 minutes a take.
- **Images (gpt-image on Renoise):** about 24 credits at 2K and 39 at 4K 1:1.

## Calls, in order
1. `get_account`: the balance. Below the batch cost, stop and tell the user.
2. Upload local images once (`upload_files`, or `request_upload` and then a curl PUT). Keep the `material:<id>`. A
   finished generation is referenced as `task:<id>`.
3. `estimate_cost` with the batch from `magi_batch.py batch`.
4. **Show the user the plan and wait for an explicit yes in chat:** scenes, seconds, credits, balance after. A
   host-level tool approval does not count.
5. `create_tasks` with the batch (each task: `model`, `label`, `duration`, `ratio`, `idempotencyKey`, `references`
   `[{ref, role: "reference_image"}]`, `prompt`). The idempotency key stops a retried call from paying twice.
6. `wait_tasks` until each task is done, then `download_results` into `RUN/SCxx/`. Name each file
   `take_<scene><version>_<taskid>.mp4`, then add it to film.json.

## Failures
- **A failed or refused task refunds its credits.** Read the reason before running it again.
- **An upload 403:** request a new upload URL and try again.
- **Moderation:** report what was refused in plain words. You may suggest a different staging of the moment, with the
  user's OK, and only when it is a genuinely different scene, not the same thing in softer words. Never reword refused
  content to get it past review. Two refusals from the example:
  - A prop sheet with hands gripping the knife was refused. The plain prop image was used instead.
  - A close-up knife draw was refused three times while two men stood chest to chest during the cloth wrap. The
    restaged scene, in which the men never touch and the wrap is filmed wide, passed. Until then the scene stayed a
    Roblox placeholder in the film.
