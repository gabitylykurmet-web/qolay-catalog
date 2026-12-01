# Storyboard v2 — procedural stickman scenes (channel standard)

All scenes are drawn in code on brand blue (#1E4FD8) by `shorts/tools/khubayb_scenes.py` (built on `stickman_scenes.py`). No AI images, no video models: the only ElevenLabs spend is the voiceover and its transcription.

Layout ("narrated" scenes): the story plays inside a framed panel at the top (y 100–900). The faceless modern narrator stickman stands below-left and reacts (shock / think / nod / awe / hands). Subtitles sit at y ≈ 1430, inside the safe zone; the right 15% stays clear of text.

**No-depiction rule:** Khubayb, the woman of the house, his captors and any Companion are never drawn — no figure, stickman, hand, silhouette or shadow. Only objects and places. The narrator never acts out Khubayb (he does not pray, wear chains or eat the grapes). No child figure, no execution imagery.

Subtitles: "the Prophet" is shown as "the Prophet ﷺ"; the spoken "peace be upon him" right after it is not shown as text (the renderer drops it), so the honorific appears once.

Every shot is ≤ 5 s or has internal motion that changes the picture at least every 3–4 s. Final cut points snap to the real voiceover timings.

| Shot | VO row | Scene | What moves | Narrator pose | Overlay |
|---|---|---|---|---|---|
| 1 | 1 | `k_hook` | heavy chain swings into frame, clanks; a bunch of grapes drops in and starts to glow, sparkles | shock | — |
| 2 | 2 | `k_dry` | dry desert under a hard sun, bare branch, cracked ground; an empty basket rocks; heat shimmer | think | — |
| 3a | 3 (to "…pleased with him", ~3.5 s) | `n_story` (reused: desert town at dawn) | sun rises, slow push | point | name card "KHUBAYB IBN ADI" (first ~2.5 s only) |
| 3b | 3 ("a companion of the Prophet ﷺ", ~3.5 s) | `k3b` road to Makkah | map-style dotted path draws itself across the desert toward a small mud-house town; a padlock icon pops at the town as the row ends | nod | — |
| 4 | 4 | `k_prison` | night; barred wooden door, padlock swings, chain slides across the floor | awe | — |
| 5 | 5–6 | `k_window` | night house with one lit window, lamp flicker, stars twinkle | nod | row 6 quote card "By Allah, I never saw a captive better than Khubayb." |
| 6 | 7 | `k_grapes` | close-up: chain links frame a glowing bunch of grapes; one grape disappears, then another (being eaten — no hand shown) | shock | source card "Sahih al-Bukhari 3045" |
| 7 | 8 | `k_rizq` | light rays from above onto the grapes, golden sparkles float down | awe | quote card "It was provision Allah gave to Khubayb." |
| 8 | 9 | `k_mat` | empty prayer mat, morning light grows across it; "2" rings pulse | nod | — |
| 9 | 10 | `k_mats` | prayer mats appear one by one in a long row into the distance | hands | source card "Sahih al-Bukhari 3045" |
| 10 | 11 | `k_hook` (reprise, calmer) | chain + glowing grapes | hands | — |
| 11 | 12 | `k_trapped` (full frame) | the narrator sits in a small dark box; a beam opens above and light pours in; he stands and looks up | (full-frame stickman) | pop text "Who provides for you?" |

| Shot | RU note |
|---|---|
| 1 | Цепь и светящийся виноград |
| 2 | Сухая пустыня, пустая корзина |
| 3a | Город на рассвете, имя текстом |
| 3b | Пунктирная дорога к Мекке, в конце появляется замок |
| 4 | Дверь темницы с замком |
| 5 | Дом ночью, светится окно; цитата |
| 6 | Крупно: виноград в кольце цепи, ягоды исчезают |
| 7 | Луч света на виноград; цитата «удел от Аллаха» |
| 8 | Пустой молитвенный коврик в утреннем свете |
| 9 | Ряд ковриков уходит вдаль |
| 10 | Снова цепь и виноград |
| 11 | Стикмен в тёмной коробке, сверху открывается свет |

**Budget:** voiceover ~760 characters + one Scribe transcription. No image credits.

Changes from v1 (Gate 1 round 1): shot 3 split into 3a/3b so nothing holds for more than ~3.5 s; name card shortened to "KHUBAYB IBN ADI" and shown only at the start of the row; honorific de-duplicated in subtitles.
