# VIDEO-TOKRAM — Tip Cue Tok Ram (5 bahagian TikTok)

Video panjang sembang **ACAP TRUMP** (host, cap merah) bersama **TOK RAM** (guest) tentang
tip cue snooker baru keluaran Tok Ram, dipecahkan kepada 5 klip TikTok 9:16 dengan
caption perkataan demi perkataan dan motion graphics (Hyperframes).

## Hasil (`output/`)

| Fail | Tajuk hook | Isi | Sumber (minit) |
|---|---|---|---|
| `TOKRAM_Bahagian1_TikTok.mp4` | Kenapa Tok Ram keluar tip sendiri? | Intro, kenapa tip penting, cue 17.5 ke atas pakai soft | 0:00–1:57 |
| `TOKRAM_Bahagian2_TikTok.mp4` | Cue berat? Pakai tip soft! | Kenapa soft untuk cue berat, "kahwin" tip & cue, spring & bite | 1:57–3:44 |
| `TOKRAM_Bahagian3_TikTok.mp4` | Rahsia tip berbulu | Tip berbulu = chalk melekat, kurang miscue, orang bakar tip, soft vs hard | 3:44–6:30 |
| `TOKRAM_Bahagian4_TikTok.mp4` | Main snooker bukan pukul kuat | Kawal bola, etika, "take it as a sport" + demo proper way | 6:53–8:38, 12:54–13:31 |
| `TOKRAM_Bahagian5_TikTok.mp4` | Tip medium & harga RM55 | Medium untuk cue 17.5 ke bawah, tester, harga RM55 / combo RM150, cawangan | 8:59–10:06, 11:35–12:50, outro |

Yang dibuang: sembang pasal muka pada cok, babak buka bungkusan, sembang Razuki/Zuki,
babak "anak bini pun lupa" (10:07–11:35), dan senyap panjang dalam setiap bahagian.

## Motion graphics setiap klip
- Hook title (3.4 s pertama) gaya papan snooker: hijau felt + bayang merah
- Badge `BAHAGIAN n/5 · TIP CUE TOK RAM` + bola merah bergolek masuk
- Name tag (ACAP TRUMP — Host, TOK RAM — Pengasas Tip & Cok) keluar ketika orang itu ada dalam kamera (dikesan automatik)
- Caption besar huruf kapital, perkataan yang sedang disebut jadi kuning
- Progress bar merah di bawah, CTA "Follow untuk Bahagian seterusnya" pada 3 s terakhir
- Semua elemen dalam zon selamat TikTok (tak tertutup butang/teks TikTok)

## Fail lain
- `transkrip/transkrip_penuh.md` — transkrip penuh bertanda masa; `transkrip/words.json` — masa setiap perkataan
- `plan/plan.json` — julat potongan, hook dan bahagian yang dibuang (ubah di sini untuk potong semula)
- `projects/partN/index.html` — komposisi Hyperframes setiap bahagian (boleh edit & render semula)
- `tools/` — skrip: `fix_words.py` (betulkan ejaan), `cut_part.py` (potong + buang senyap),
  `who_on_camera.py` + `place_tags.py` (kesan siapa dalam kamera), `gen_part.py` (jana Hyperframes)

## Render semula
```bash
python3 tools/cut_part.py source.MOV transkrip/words.json plan/plan.json 1 parts/
python3 tools/who_on_camera.py parts/part1_cut.mp4 && python3 tools/place_tags.py parts/part1.json
python3 tools/gen_part.py parts/part1.json proj/part1 <folder-node_modules-gsap-fontsource>
cd proj/part1 && npx hyperframes render -o out.mp4 -q delivery
```
