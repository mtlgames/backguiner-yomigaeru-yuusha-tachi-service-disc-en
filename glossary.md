# Glossary - BackGuiner: Yomigaeru Yuusha-tachi - Service Disc

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
The tables start from the Kakusei-hen repo's `glossary.md` (D10), so all discs read as one story. New here: every row marked
"part 2" and the section "Part 2". The Hishou-hen repo should take those over.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (Name-san). Name order: Western (given name first).
- Romanisation source: official English names where they exist, else an earlier fan patch, else Hepburn without macrons.
  No official English spelling of a character or robot was found (web search, 2026-12-23); invented katakana names use
  the most plausible Latin spelling (the prequel's D14).
- Credits: English.
- Register / flavour: spoken, present-day American English for the police; formal, slightly archaic for the Rigolz court.
  Voices: `docs/style-reference.md`. Sound effects: *Slam!* style.
- Abbreviations: full names and terms everywhere, prefer engine changes over shortening. "HQ", "HP", "EXP", "LV", "BP" and
  floor labels (1F, B1F) are the game's own or ordinary words.

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...', ・・・ / … -> ..., ！？ -> !?, （thought） -> (thought).
- `...` between words is followed by a space; at the start of a line it is not: `...What? You... again?`
- Ranks and titles go in front: Captain Segawa, Superintendent Suda, Vice-Captain. 隊長 alone is "Captain".
- Boxes of the talk window hold 3 lines; `tools/batches.py merge` breaks the lines, nobody types `[n]` in dialogue.

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 水樹 慎 / 水樹 | Shin Mizuki / Mizuki | | hero, 16 | Makoto |
| 慎君 / 慎くん | Shin-kun | | | |
| 水樹君 / 水樹慎くん | Mizuki-kun / Shin Mizuki-kun / Shin Mizuki | | Suda; Eri's introduction | |
| 慎 | Shin | | | Sin |
| 緑川 なつみ / 緑川 | Natsumi Midorikawa / Midorikawa | | heroine, 16 | |
| 緑川君 | Midorikawa-kun | | Suda | |
| なつみ | Natsumi | | | |
| 瀬川 巴 / 瀬川巴 | Tomoe Segawa | | captain, 29 | |
| 瀬川君 | Segawa-kun | | Suda | |
| 瀬川 | Segawa | | | |
| 瀬川隊長 / 瀬川隊長達 | Captain Segawa | | | |
| 相田 ひびき / 相田ひびき | Hibiki Aida | | vice-captain, medic, 26 | |
| 相田 | Aida | | | |
| ひびき | Hibiki | | | |
| 矢代 要 / 矢代要 | Kaname Yashiro | | half American, 24 | |
| 矢代 | Yashiro / Kaname | | | |
| 要 | Kaname | | | |
| 草加 雫 / 草加雫 | Shizuku Kusaka | | bombs, tomboy, 20 | Soka |
| 雫 | Shizuku | | | |
| 宮下 絵里 / 宮下絵里 | Eri Miyashita | | guns, 22 | |
| 宮下 | Miyashita | | | |
| 絵里 | Eri | | | |
| 苗場 菜々美 / 苗場菜々美 | Nanami Naeba | | recruit, 19 | |
| 菜々美君 | Nanami-kun | | Suda | |
| 菜々美 | Nanami | | | |
| 須田 警視 / 須田警視 | Superintendent Suda | | | |
| 須田 | Suda | | | |
| 小太郎 | Kotaro | | demon child, serves Suzune | Kotarou |
| 麻生 鈴音 | Suzune Aso | | sequel character | Asou |
| 鈴音様 | Suzune-sama | | | |
| 鈴音 | Suzune | | | |
| 麻生 朱鷺丸 | Tokimaru Aso | | sequel character | |
| 朱鷺丸様 | Tokimaru-sama | | | |
| 鈴木 舞子 | Maiko Suzuki | | sequel character | |
| 舞子 | Maiko | | | |
| 湊 響子 | Kyoko Minato | | sequel character | |
| 響子 | Kyoko | | | |
| 柏原 涼 | Ryo Kashiwabara | | sequel character | |
| 勝屋 綾 | Aya Katsuya | | sequel character | |
| 神田 | Kanda | | | |
| 長老 | Elder | | | |
| ライゼツ | Raizetsu | | Shin's Guiner form and past life | |
| ゼルウィード | Zelwied | | Natsumi's Guiner form and past life | Zelweed |
| ミズハ | Mizuha | | Suzune's Guiner form | |
| ネル | Nel | | Tokimaru's Guiner form (guess: by table order) | |
| ゲーベンタイガー | Geben Tiger | | | |
| ルシータ | Lucita | | queen of the Rigolz, woman | Lucia |
| ギジュウ | Giju | | her chief retainer, Juri's father, old man | Gijuu |
| ジュリ | Juri | | Giju's daughter, a Death Dragon commander | Julie |
| ヤタ | Yata | | Death Dragon, polite schemer | |
| マサミツ | Masamitsu | | Death Dragon, warrior | |
| モリマサ | Morimasa | | Death Dragon | |
| サヤ | Saya | | Death Dragon not yet revived | |
| グローベックス | Grobex | | human mad scientist | Globex |
| ヒオウ | Hio | | the home planet of the Crossmen, destroyed by a comet (part 2) | |
| アズダブ | Azdab | | Lucita's lady-in-waiting, demure and cold | |

## Part 2 (this disc's text for stages 10-18)
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 神田 二佐 / 神田二佐 | Colonel Kanda | | part 2: a lieutenant colonel, addressed as "Colonel"; the full rank only on his card (`034:2413`) | |
| 神田真人二佐 | Lieutenant Colonel Masato Kanda | | his card | |
| 神田 真人 | Masato Kanda | | Defense Agency; reading of the given name is the usual one | |
| 須田 隆二 | Ryuji Suda | | | |
| 湊君 / 湊くん | Minato-kun | | Kanda | |
| 湊さん | Minato-san | | | |
| 響子さん | Kyoko-san | | | |
| 瀬川先輩 | Segawa-senpai | | Kyoko | |
| 舞子ちゃん | Maiko-chan | | Kaname | |
| 慎さま | Shin-sama | | Suzune | |
| ライゼツ共 | Raizetsu | | | |
| ギジュウ殿 | Giju-dono | | | |
| トキマル / スズネ | Tokimaru / Suzune | | names in the villains' mouths | |
| 麻生 莢 | Saya Aso | | list of characters | |
| ガジョウ | Gajo | | list of characters | |
| 今井 由香 | Yuka Imai | | singer of the opening | |
| 整備班長 | Maintenance Chief | | gruff, cheerful, "pal" | |
| クロスマン | Crossman / Crossmen | | invaders from Hio | |
| クラッシャー | Crushers | | | |
| ゼノン | Xenon | | Air Force model | Zenon |
| ジェソ | Jeso | | Suzune's Shell | |
| ジェバイス | Gervais | | Maiko's Shell | |
| バイッシュ改 | Baisch Kai | | Kyoko's Shell; 改 on every machine and weapon is "Kai" (unit column 80 px) | |
| ゼフロス改 | Zephros Kai | | | |
| ダバイル改 | Dabail Kai | | | |
| ベッケルス | Beckers | | giant creature under Kyoto | |
| ルレベラ | Lurebella | | demon of stage 15 | |
| アウシュ | Ausch | | vehicle demon Morimasa wears | |
| バイオインセクター | Bio-Insector | | insects of Lucita's guard | |
| 次元振動弾 | Dimension Quake Bomb | | | |
| ランカプセル | Ran Capsule | | seals the Guiners' spirits | |
| ＢＣＳ | BCS | | brain-wave control system | |
| Ｐモジュール | P-Module | | part for upgrades | |
| フル・リペア / ﾌﾙ･ﾘﾍﾟｱ | Full Repair | | | |
| 弾薬ﾊﾟｯｸ | Ammo Pack | | | |
| ﾌﾛｰﾄﾎﾞﾑ / フロートボム | Float Bomb | | | |
| ビームバリア | Beam Barrier | | | |
| １６番基地 | Base 16 | | the lab under Fujino | |
| Ｎ５１地区 | District N51 | | Kyoto | |
| 京都 | Kyoto | | | |
| コンビナート | chemical plant / Chemical Plant | | stage 15 | |
| 裏切りの戦場 / うらぎりの戦場 | Battlefield of Betrayal | | subtitle of part 2, title of chapter 18 | |

## Organisations and places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 特殊警察機動隊 | Special Police Mobile Unit | | | |
| 特機隊 | Mobile Unit | | its short name | |
| 特機 | Mobile Unit | | | |
| 特警本部 | Special Police HQ / Special Police headquarters | | | |
| 特警病院 | Special Police hospital | | | |
| 特警 | Special Police | | | |
| 特警隊員 | Special Police Officer | | | |
| 警察庁 | National Police Agency | | | |
| 防衛庁 | Defense Agency | | | |
| 特殊戦略局調査室 | Research Office of the Special Strategy Bureau | | Tomoe's old job | |
| 自衛隊 | Self-Defense Force | | | |
| 陸上自衛隊 / 陸自 | Ground Self-Defense Force / Ground Force | | spoken 陸自: "the Ground Force" | GSDF |
| 空自 | Air Self-Defense Force / Air Force | | | |
| 海上自衛隊 | Maritime Self-Defense Force | | | |
| 陸自隊員 | Ground Force Soldier | | speaker | |
| 陸自さん | the Ground Force people | | Nanami, in a movie; no -san on an organization | |
| 空自隊員 | Air Force Soldier | | | |
| 岩田駐屯地 | Iwata Garrison | | | |
| 木更津 | Kisarazu | | | |
| 富士野 | Fujino | | the coup four years ago | |
| 浅見山 | Mt. Asami | | | |
| 東京湾横断トンネル | Tokyo Bay Tunnel | | | |
| シミュレーションルーム | Simulation Room | | | |
| メディカルルーム | Medical Room | | | |

## Terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| バックガイナー | Back Guiner | | official: the closing logo in `MOV035` reads BACK GUINER (D10) | BackGuiner, Back Gainer |
| よみがえる勇者たち | The Heroes Reborn | | subtitle of the series | |
| ガイナー転生 | Guiner Reincarnation | | subtitle of part 1 | |
| ガイナー | Guiner | | from the same logo | Gainer, Gyner |
| ガイナー化 | Guiner | | | |
| ｶﾞｲﾅｰﾁｪﾝｼﾞ | Guiner Change | | | |
| 覚醒編 | Awakening Chapter | | part 1; this disc retells it | |
| 飛翔編 | Soaring Chapter | | part 2 | |
| 完結編 | Final Chapter | | part 3, never released | |
| ビング | Ving | | official logo VING | Bing |
| リゴルズ | Rigolz | | same in the plural | Rigols |
| 妖魔 | demon / demons | | ordinary noun | |
| 妖魔さん | Mr. Demon | | what the others call Kotaro | |
| 死鬼龍 | Death Dragon | | rank of the four commanders | |
| 人造リゴルズ | artificial Rigolz | | | |
| シンクロ | synchro / synchronize / synchronizing / synchronized / sync | | | |
| シンクロ率 | synchro rate | | | |
| シンクロレベル | Synchro Level | | | |
| ｼﾝｸﾛﾚﾍﾞﾙ | Synchro Level / Synchro | | "Synchro" only in the panels too narrow for both words | |
| シェル | Shell | | police robots; the army says Armored Trooper | |
| Ｐ兵器 | P-Weapon | | | |
| 機甲兵 | Armored Trooper | | | |
| 機甲兵団 | Armored Corps | | | |
| ガルデラント | Galderant | | transport plane | |
| リブラル | Libral | | mass-produced Shell | Liberal |
| ゼフロス | Zephros | | | |
| ダバイル | Dabail | | Ground Force model | |
| キングリード | Kinglead | | Shin's Shell | |
| ツグミ | Tsugumi | | Natsumi's Shell | |
| バイッシュ | Baisch | | Tomoe's Shell | |
| バスクス | Vascus | | Hibiki's Shell | |
| スイラン | Suiran | | Kaname's Shell | |
| シグナス | Cygnus | | Eri's Shell | |
| ガルバン | Galvan | | Shizuku's Shell | |
| ガルバン様 | mighty Galvan | | Shizuku boasting | |
| ミカガミ | Mikagami | | Nanami's Shell | |
| カランボン | Carambon | | demon of stage 5 | |
| クエーガー / ｸｴｰｶﾞｰ | Quaeger | | | |
| スパイドル / ｽﾊﾟｲﾄﾞﾙ | Spidol | | | |
| エルファンガス / ｴﾙﾌｧﾝｶﾞ | Elfungus | | the weapon list cuts the Japanese off | |
| グレイロック / ｸﾞﾚｲﾛｯｸ | Greylock | | | |
| イル・クライ / ｲﾙ･ｸﾗｲ | Il Kry | | | |
| ヘルコ / ﾍﾙｺ | Helco | | | |
| ボンズーウ / ﾎﾞﾝｽﾞｰｳ | Bonzuu | | | |
| ビブロー / ﾋﾞﾌﾞﾛｰ | Bibrow | | | |
| マーカス / ﾏｰｶｽ | Marcus | | "Beam Whip" and "Earth Slash" leave it out | |
| フロブロス / ﾌﾛﾌﾞﾛｽ | Flobros | | | |
| シュバース / ｼｭﾊﾞｰｽ | Schvers | | | |
| ゼルバーシュ / ｾﾞﾙﾊﾞｰｼｭ | Zelbarsh | | | |
| サイコウェーブ / ｻｲｺｳｪｰﾌﾞ | Psychowave | | | |
| リペアモジュール / ﾘﾍﾟｱﾓｼﾞｭｰﾙ | Repair Module | | | |
| リペアキット / ﾘﾍﾟｱｷｯﾄ | Repair Kit | | | |
| 補給キット | Supply Kit | | | |
| ナパームロケット / ﾅﾊﾟｰﾑﾛｹｯﾄ | Napalm Rocket | | | |
| レーザーナイフ / ﾚｰｻﾞｰﾅｲﾌ | Laser Knife | | | |
| エアリアルエッジ / ｴｱﾘｱﾙｴｯｼﾞ | Aerial Edge | | Zelwied | |
| レインギーシュート / ﾚｲﾝｷﾞｰｼｭｰﾄ | Raingy Shoot | | Zelwied | |
| ヒールハレーション / ﾋｰﾙ･ﾊﾚｰｼｮﾝ | Heal Halation | | Zelwied | |
| ヒールシャイン / ﾋｰﾙ･ｼｬｲﾝ | Heal Shine | | Zelwied | |
| デッドリークラッシュ | Deadly Crush | | shout of ﾃﾞｯﾄﾞﾘｰ･ｸﾗｽﾀｰ | |
| ﾃﾞｯﾄﾞﾘｰ･ｸﾗｽﾀｰ | Deadly Cluster | | Raizetsu | |
| ソウルボルケイト / ｿｳﾙ･ﾎﾞﾙｹｲﾄ | Soul Volcate | | Raizetsu | |
| ビートクラッシュ / ﾋﾞｰﾄｸﾗｯｼｭ | Beat Crash | | Raizetsu | |
| グレイブナックル / ｸﾞﾚｲﾌﾞﾅｯｸﾙ | Grave Knuckle | | Raizetsu | |
| 地精・還命流 | Stream of Life | | Mizuha; the weapon list has 96 px | |
| 破魔・槍天撃 | Demonbane Lance | | Mizuha; the weapon list has 96 px | |
| 霊球・滅砕弾 | Spirit Shatter | | Mizuha; the weapon list has 96 px | |
| 地爆・結界震 | Barrier Quake | | Mizuha; the weapon list has 96 px | |
| 連打・虚空拳 | Void Barrage | | Nel; the weapon list has 96 px | |
| 烈破・牙穿撃 | Rending Fang | | Nel; the weapon list has 96 px | |
| 氷河・不動斬 | Glacial Slash | | Nel; the weapon list has 96 px | |
| 飛天・流星弾 | Soaring Meteor | | Nel; the weapon list has 96 px | |

## Staff names the game itself spells in English (opening movie `MOV001`; use for the ending credits)
Ryozo Sugawara, Hisashi Hirai, Ken Otsuka, Takumi Jizomoto, Yuichi Masuda, Hideyuki Tanaka, Noriko Takahashi,
Takashi Furukawa (Studio F), Kenichi Nohira (Studio F), Takao Kishida, Ving Kid's, Kenichi Hirasawa, Takashi Noto.

Only in this disc's opening (`MOV036`), in Japanese; the readings are guesses: 竹本純 Jun Takemoto, 森川悟 Satoru Morikawa,
国井稔 Minoru Kunii.

## Weapons named after the machine that carries them (`script/status.tsv`, `sta2:140`-`169`)
The owner goes first (Il Kry Scream, Flobros Beam, Schvers No. 1), so its name never reads as the object of a verb. If the box is too
narrow for both, the weapon stands alone (Beam Whip, Earth Slash, Bio-Missile). Same wording as in the Hishou-hen repo (D11).
