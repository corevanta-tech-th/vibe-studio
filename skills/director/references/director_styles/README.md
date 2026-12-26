# Director Style Modules

Style overlays used by the `director` skill. Each file is a coherent lens — narrative tendencies, camera grammar, lens kit, lighting, palette, editing rhythm, sound, performance, a machine-readable parameter block, a transferable shot checklist, and a worked example — that overrides defaults in the main workflow when the user asks for an "in the style of X" treatment.

These are **reference modules**, not standalone skills. The host agent never loads them on its own. The main skill pulls exactly one in at Step 4 (Style lens selection) when a style is named.

> Usage rule: these files describe high-level methods only. Do not copy specific shots, lines, characters, plots, or other copyrighted expression from any director's actual films. Use them to inform original work.

## Available styles

| File | Director | Lens in one line |
|---|---|---|
| [01_spielberg.md](01_spielberg.md) | Steven Spielberg 斯皮尔伯格 | Emotional mainstream narrative, family stakes, awe via reaction-before-reveal |
| [02_hitchcock.md](02_hitchcock.md) | Alfred Hitchcock 希区柯克 | Suspense via shared knowledge, voyeurism, mistaken identity, controlled withholding |
| [03_kubrick.md](03_kubrick.md) | Stanley Kubrick 库布里克 | Wide-angle one-point perspective, central symmetry, cold formalism, allegory |
| [04_kurosawa.md](04_kurosawa.md) | Akira Kurosawa 黑泽明 | Epic ensemble, humanism, weather as drama, dynamic action space |
| [05_scorsese.md](05_scorsese.md) | Martin Scorsese 斯科塞斯 | Urban energy, guilt, voice-over, kinetic camera, moral fall |
| [06_fellini.md](06_fellini.md) | Federico Fellini 费里尼 | Dream logic, circus parade, autobiographical fantasy, grotesque tenderness |
| [07_bergman.md](07_bergman.md) | Ingmar Bergman 伯格曼 | Interior psychological drama, face close-ups, existential silence |
| [08_tarkovsky.md](08_tarkovsky.md) | Andrei Tarkovsky 塔可夫斯基 | Poetic time, long takes, water and fire, spiritual search |
| [09_wong_kar_wai.md](09_wong_kar_wai.md) | Wong Kar-wai 王家卫 | Urban loneliness, missed connections, neon, fragmented memory, voice-over |
| [10_nolan.md](10_nolan.md) | Christopher Nolan 诺兰 | High-concept structure, time puzzles, large-format practical spectacle |
| [11_villeneuve.md](11_villeneuve.md) | Denis Villeneuve 维伦纽瓦 | Monumental scale, mist, geometric symmetry, low-rumble silence |
| [12_fincher.md](12_fincher.md) | David Fincher 芬奇 | Surgical control, teal-amber palette, procedural investigation, restrained dread |
| [13_refn.md](13_refn.md) | Nicolas Winding Refn 雷弗恩 | Neon color blocks, symmetric ritual framing, slow gaze, sudden violence |
| [14_bi_gan.md](14_bi_gan.md) | Bi Gan 毕赣 | Misty SW-China small towns, single ultra-long take, dream-memory loops, poetic voice-over |
| [15_zhang_yimou.md](15_zhang_yimou.md) | Zhang Yimou 张艺谋 | Saturated single-color fields, mass choreography as image, folk-ritual iconography |
| [16_hou_hsiao_hsien.md](16_hou_hsiao_hsien.md) | Hou Hsiao-hsien 侯孝贤 | Static distant long take, doorway depth, real-time duration, ellipsis over exposition |
| [17_park_chan_wook.md](17_park_chan_wook.md) | Park Chan-wook 朴赞郁 | Baroque revenge, improbable camera geometry, ironic beauty over cruelty, pattern density |
| [18_malick.md](18_malick.md) | Terrence Malick 泰伦斯·马力克 | Available light, wide wandering handheld at magic hour, whispered voice-over, associative montage |
| [19_michael_mann.md](19_michael_mann.md) | Michael Mann 迈克尔·曼 | Urban night as a cold luminous field, professional competence, loneliness as architecture |
| [20_coen_brothers.md](20_coen_brothers.md) | Coen Brothers 科恩兄弟 | Deadpan geometric dark comedy, wide low-mounted moves, fate as a flat joke |

## Module structure

Every module follows the same section order, so switching lenses is a diff and adding one is a template fill:

```markdown
## 一句话镜头 / Lens in one line              # bilingual, 20 words or fewer each
## 适用场景                                   # when to reach for it
## 反例：这不是什么 / What this lens is NOT     # the adjacent styles it gets confused with
## 核心风格关键词
## 叙事方法
## 镜头语言
## 灯光与色彩
## 剪辑节奏
## 声音与音乐
## 人物与表演
## 风格参数 / Style parameters                # machine-readable YAML override block
## 可迁移拍摄清单                              # 6-8 checkable imperatives
## 落地示例 / Worked example                   # the shared control scene, this lens
```

Two sections carry most of the practical weight:

- **反例 / What this lens is NOT** names the adjacent style each director gets confused with and states the mechanical difference. Kubrick and Fincher are both cold and controlled — one presses people into architecture with a wide lens and one-point perspective, the other isolates them as specimens with long-lens compression. That distinction is what makes an overlay produce a different film rather than a different adjective.
- **风格参数 / Style parameters** is a YAML block the main skill reads directly: lens kit in mm, preferred and forbidden camera moves, motion budget, shot-size bias, composition patterns, key quality and ratio, palette, average shot length, transition bias, sound policy, performance register, aspect bias, and what that style must avoid.

Every module ends by directing the **same** control scene — a person stands at a closed apartment door holding something they intend to give away, hesitates, and leaves without knocking — so the twenty files can be read side by side as twenty answers to one question.

## See it in action

[example_comparisons.md](example_comparisons.md) takes a single scene and treats it under eight lenses back to back, with a matrix of what each one changes and a "choosing a lens" table covering all twenty. Load it at Step 4 whenever a lens has to be chosen — the user named two directors, or named none and wants to see what an overlay concretely buys. Every figure in it is quoted from a module; where they disagree, the module wins.

## How the director uses these

1. The user names a director or asks for "in the style of X".
2. The skill loads exactly one file and lets its `风格参数` block override the director's book (step 5: lens, camera, light, palette, editing rhythm, sound, performance), the shot list (step 7: shot families, moves, average shot length, aspect) and the translation to vibe-video (step 10: "Style lens → defaults" in `SKILL.md`). `avoid` lists what must not appear in the frame.
3. Precedence is **director lens > genre playbook > project tone > skill defaults**.
4. If no director is named, use [../genre-playbooks.md](../genre-playbooks.md) and the project's own tone.

Only one style is active at a time. If a user names two, pick the one that better serves the scene's dramatic core, say so in one line, and note what the other would have changed: [example_comparisons.md](example_comparisons.md) makes that comparison in one read.

## Adding a new style

Create `NN_<slug>.md` in this directory (the next free number) with the section structure above, a complete `风格参数` block and the shared worked-example scene. Then add it to the table above and to the `description` in `SKILL.md`. Where the signature depends on a wide frame, end `镜头语言` with a bullet beginning `竖幅（9:16）改写：` that says what the rule becomes vertically.
