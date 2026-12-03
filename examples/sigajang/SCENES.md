# Sigajang Laleng Lipa: whole-film rebuild plan (Roblox film → painterly MAGI-2)

**Source:** `out/sigajang_laleng_lipa_r4.mp4` (108.3 s, 52 shots; `runs/film_full/shots.json`, `film_grid.jpg`).

**Method:** the v5 text-first recipe, one MAGI-2 clip per scene, each clip as long as its scene in the film.
- **Sound:** the finished film keeps the original soundtrack (`out/mix.wav`: voice-over, music, effects) and the film's
  own word-by-word captions. MAGI's generated sound is dropped, so every clip lines up with the narration that already
  exists.
- **Locked references for every clip:**
  - Raka: task:678281, the clean sheet.
  - Daeng: task:678282, the clean sheet.
  - Sari: material:904632, the sheet you attached.
  - The badik: material:904633, the film's prop.
  - The village elder drummer: task:652664.
  - No world image: places are described in text, which stopped the banner sarong.

| Scene | Film time | Narration (Indonesian voice-over) | What we see (rebuilt from the Roblox shots) | Light | Clip | Credits |
|---|---|---|---|---|---|---|
| SC01 Hook | 0.0–13.0 | "Di tanah Bugis, kalau dua sahabat… beradu badik di dalam satu sarung… Raka dan Daeng sudah bersahabat sejak kecil. Tapi semuanya" | Night, one sarong. Close two-shot of the pair in the cloth, a badik slowly drawn, an overhead of red and black inside the ring, faces locked (shots 1–5) | moon + torches | 13 s | 143 |
| SC02 Love | 13.0–19.2 | "berubah ketika mereka jatuh cinta pada perempuan yang sama. Namanya Sari." | Golden afternoon beach: Raka and Daeng walk the shore as friends, both turn and see Sari, close on Sari's face (shots 6–9) | golden hour | 6 s | 66 |
| SC03 Quarrel | 19.2–25.9 | "Awalnya, mereka mencoba menyelesaikan masalah baik-baik. Tapi keduanya sama-sama nggak mau mengalah." | Late sunset on the pier: they talk, then argue; Raka stands and turns away; Daeng won't look back (shots 10–13) | red sunset | 7 s | 77 |
| SC04 The tradition | 25.9–46.4 | "…ada tradisi… Sigajang Laleng Lipa… masuk ke dalam satu sarung, lalu bertarung… Sarungnya sempit… Ini soal siri'… kehormatan keluarga." | Huge red sun on the sea; silhouettes step into one sarong; an overhead of the tight cloth ring; the families watch in silence; silhouettes before the sun disc (shots 14–21) | blood-red sunset, silhouettes | 20 s | 220 |
| SC05 That night | 46.4–53.1 | "Malam itu, kedua pria sudah bersiap. Badik sudah dicabut. Satu sarung dibentangkan. Keduanya masuk…" | Night: Raka's close-up as he readies; a badik drawn from its sheath (the only sheath in the film); the sarong spread on the sand; both step in (shots 22–27) | moon + torches | 7 s | 77 |
| SC06 The fight | 53.1–63.3 | "Gendang mulai ditabuh… Sari berteriak… sudah terlanjur bertarung." | **v5, already made** (678316): drum, combination, the cloth reversal, the lock, Sari held back, the slash | night | done | 0 |
| SC07 The wound, the choice | 63.3–77.1 | "…salah satu badik mengenai tangan Raka. Melihat sahabatnya terluka, Daeng langsung menghentikan serangannya…" | Raka's hand is struck. Sari's horror. Daeng freezes mid-attack, sees his friend, his face breaks, he lowers his blade (shots 36–42) | night, the torches dimming | 14 s | 154 |
| SC08 Alive | 77.1–83.7 | "Raka pun menjatuhkan badiknya. Malam itu, keduanya keluar dari sarung… terluka, tetapi masih hidup." | Raka's badik drops into the sand; they step out of the sarong together; Sari closes her eyes in relief (shots 43–46) | night | 7 s | 77 |
| SC09 Pesse | 83.7–94.7 | "…harga diri bukan segalanya… Pesse… jangan sampai kita merasa menang, sementara orang lain harus menderita." | Dawn: the two sit side by side on the sand; Daeng binds Raka's hand with a strip of cloth; they share a look (shots 47–49) | pale dawn | 11 s | 121 |
| SC10 The question | 94.7–108.3 | "Inilah Sigajang Laleng Lipa… Kalau kamu jadi Daeng, apakah kamu bisa menghentikan pertarungan demi menyelamatkan sahabatmu?" | A wide dawn beach, the village waking; the two friends walk away along the shore, the sarong folded over Daeng's shoulder (shots 50–52) | dawn into morning | 14 s | 154 |

**Total:** 9 new clips, 99 s, **1,089 credits** (one take each), against a balance of 1,853. That leaves about 760 for
retakes.

**Assembly:** the clips are cut to the exact scene lengths and laid over `mix.wav`, the film's captions are burned in
again, and the Renoise logo is added. The output is 1080 × 1920, 30 fps, 108 s.

## The wound (SC07)

The story turns on a badik striking Raka's hand. All the fight takes so far are bloodless. **Default:** show it without
blood or a visible cut. Daeng's blade clips the back of Raka's hand, Raka's badik drops and he clutches the hand to his
chest; in SC09, a cloth binding shows it was hurt. This keeps the story and passes moderation.

## Inputs, from 2026-12-03 (your call: text-based)

Every scene's MAGI-2 clip gets only these images:
- Raka: task:678281.
- Daeng: task:678282.
- Sari: material:904632, only in scenes where she appears.
- The badik: material:904633.
- **The Sigajang Laleng Lipa look sample:** material:895667 (your painting).

Everything else is text written from the Roblox shots of that scene: the world, the light, the shots, the poses and the
timing. There are no first frames and no world plates.

Risk to watch: the sample shows both men holding the cloth's top edge in their knife fists. MAGI copied that pose in
earlier takes. The prompt keeps the poses in the text, and the audit checks the cloth in every scene.

## The sarong, every scene (your correction, 2026-12-03)

Always real woven fabric, as in a live-action historical film: one rectangular length of plaid silk, wrapped around both
men and knotted and tucked at their waists, hanging to the shins. It has gravity, folds, creases and pull, and it reacts to
every move. Never a tube, ring, arena, wall, tunnel or circular cloth world, and never a rotating overhead. The Roblox
text's "tube" is to be read through this rule. The full wording is in SC01/prompt_sc01_v4.md.
