# Storyboard v3 (option A, approved by the user: AI still images + ffmpeg motion)

The user chose option A for all Shorts: still images animated with ffmpeg (slow zoom/pan, crossfades) plus an ElevenLabs voiceover. No video-model prompts are needed.
Image model: `gpt-image-2.5-sunburst`. This ID is listed by the ElevenLabs tool, and an estimate of about 190 credits per image succeeded. Each image is generated once (generations_count 1).

**Rules for every image prompt:**
- end with "no people, no human figures, no hands, no silhouettes, no shadows of people, no text, no letters, no writing"
- the only exception is image J (faceless stickman)

All text (name, quotes, source cards, subtitles) is added in ffmpeg, never by the image model.

**Safe zone (1080×1920):**
- subtitle baseline at y ≤ 1440 px
- side margins ≥ 65 px
- right 15% (x > 918 px) kept clear of text
- quote and source cards sit in the upper-middle band (y 300–1100)

Each shot lasts ≤ 5 s, and every new shot is a beat (cut, card or SFX).

| Shot | VO row | Time | Image | Motion / overlay | SFX |
|---|---|---|---|---|---|
| 1 | 1 | 0–3 | A | fast push-in | coins clinking |
| 2 | 2 | 3–8 | B | fast zoom-in at 3 s; name card "ABU BAKR · may Allah be pleased with him" snaps in at 3.3 s; at 5.5 s hard cut to a tighter crop of B with a light flash | wind, soft hit at 5.5 s |
| 3 | 3 | 8–13.5 | C | slow zoom on both pouches; text pop "Today I'll beat Abu Bakr" at 11 s | — |
| 4 | 4 | 13.5–16 | C (tight crop on the half-full pouch) | quick push | coin drop |
| 5 | 5 | 16–19.5 | D | zoom-out reveal | soft whoosh |
| 6 | 6 | 19.5–23.5 | E | slow push toward the lamp | lamp flicker |
| 7 | 7 | 23.5–27.5 | E (crop on the lamp flame) | quote card "I have left them Allah and His Messenger" | low hit |
| 8 | 8 | 27.5–31 | F | pan right; source card "Jami' at-Tirmidhi 3675" | page turn |
| 9 | 9 | 31–37 | G | push toward the cave mouth; at 34 s cut to a tighter crop of the entrance; card "Quran 9:40" | distant footsteps, wind |
| 10 | 10 | 37–41 | G (crop on the footprints in the sand) | slow push | footsteps stop |
| 11 | 11 | 41–46.5 | H | tilt up; quote card at 41.5 s, source card "Sahih al-Bukhari 3653" at 44 s | silence → soft wind |
| 12 | 12 | 46.5–51.5 | I | slow push along the road; three text beats, one per sentence | wind |
| 13 | 13 | 51.5–55 | J | gentle zoom-in; question text at the end | coin drop |

**Image prompts (EN). Append the rules suffix to A–I.**
- **A:** Close-up of gold and silver coins pouring onto desert sand, dramatic low sun, dust in the air, cinematic
- **B:** Ancient desert town of mud-brick houses and date palms at dawn, soft golden light, empty streets, calm sky with empty space at top
- **C:** Two old leather pouches on a rough wooden table, one full of coins and one only half full, warm oil-lamp light
- **D:** Sacks of grain, coins, jewelry and folded cloth piled high in an empty mud-brick room, single shaft of light from a small window
- **E:** Simple empty home interior at night, bare floor mats, one small clay oil lamp glowing on the floor, peaceful
- **F:** A closed old leather-bound book on a wooden stand, candlelight, plain cover with no markings
- **G:** Inside a rocky mountain cave at night looking out through the entrance, moonlight, footprints in the sand at the entrance, tense mood
- **H:** Vast night sky full of stars over desert mountains, Milky Way, peaceful
- **I:** Empty desert road at dawn stretching toward mountains, two lines of footprints in the sand side by side, hopeful light
- **J:** Minimal flat vector illustration: a faceless stick figure with a plain round white head and no facial features, in modern clothes, dropping a coin into a charity box, solid brand blue #1E4FD8 background, clean white lines, no text

| Shot | RU note |
|---|---|
| 1 | Монеты на песке |
| 2 | Древний город на рассвете, имя текстом |
| 3–4 | Два мешочка, затем крупно половинный |
| 5 | Гора имущества |
| 6–7 | Пустой дом и лампа, цитата текстом |
| 8 | Закрытая книга, источник текстом |
| 9–10 | Пещера ночью, следы на песке |
| 11 | Звёздное небо, цитата и источник |
| 12 | Дорога и две цепочки следов рядом |
| 13 | Современный стикмен без лица у ящика для садаки |

**Budget:**
- 10 images × ~190 = ~1,900 credits
- voiceover ~720 characters
- total ~2,600 of the ~9,175 credits left

## Size and crop chain (fix from Gate 1, round 2)
- Generate each image as a **portrait 1024×1536 (2:3)**, the model's native portrait size. Say "vertical portrait composition, main subject centered" in every prompt.
- Each image is upscaled once with Lanczos to 1440×2160 and centre-cropped to 1216×2160 (9:16, about 13% horizontal headroom). Then zoompan runs at 1.00–1.12 to 1080×1920 at 30 fps:
  `scale=1440:2160:flags=lanczos,crop=1216:2160,zoompan=z='min(zoom+0.0008,1.12)':d=<frames>:s=1080x1920:fps=30`
- **Tight crops (shots 2b, 4, 7, 10)** are limited to at most 1.6× magnification of the source. The crop window must be at least 640×960 source px, so at most about 1.7× upscale; ffmpeg applies a light unsharp to soften the loss. If a crop looks soft at Gate 2, swap it for a zoompan of the full frame toward that area.
- Shot timings follow the v3 script, and the final cut points come from the real voiceover audio.
