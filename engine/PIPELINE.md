# Jajjilar ishlab chiqarish quvuri (Claude uchun)

Bu papkadagi kod /home/claude/m3d ichida ishlashga yozilgan (yo'llar qattiq yozilgan):
    mkdir -p /home/claude/m3d && cp -r engine/* /home/claude/m3d/
    pip install --break-system-packages bpy cairocffi opencv-python-headless numpy   # agar yo'q bo'lsa

Uslub: 3D, CoComelon'ga o'xshash yorqin bolalar uslubi, faqat O'Z personajlarimiz
(scene.py dagi Animal klassi: quyoncha, kuchukcha, ayiqcha, pingvin va h.k.). CoComelon personajlari/logotipi TAQIQLANGAN.
Til: o'zbekcha (lotin). Har doim "Made for kids" (made_for_kids=true).

## 15 soniyalik vertikal Short (540x960 render -> 1080x1920)
Namuna: s15/short1.py (chana), short2.py (tish yuvish), short3.py (muz ustida).
- Yangi short: s15/shortN.py yarating (common15.py ni exec qiladi; stateless animate(t) — har kadrda hamma obyektni o'rnating/yashiring).
- Musiqa: s15/music15.py (numpy sintez) — yangi kuy uchun parametrlarni o'zgartiring.
- Matn/qo'shiq so'zlari: s15/compose15.py (N argument). Shriftda "—" belgisi yo'q.
- Render: s15/run15.sh namunasi — 2 ta jarayon (oldinga/orqaga), har biri 1 thread, KO'PI BILAN 2 ta Blender (8GB RAM, ko'proq bo'lsa OOM).
  Cycles CPU, 5-7 sample, adaptive, OIDN, persistent_data. 15 s short ~1 soat.
- Cover: python3 make_cover_top2.py <kadr.jpg> <chiqish.jpg> "Sarlavha|2-qator" "Pill matni"  (yuzlar ko'rinadigan kadrni tanlang)
- Tekshirish: render oldidan va keyin bir nechta kadrni ko'zdan kechiring.

## Gorizontal video (960x540 render)
Namuna: trip.py + music_trip.py + compose_trip.py + run_trip.sh ("Jajjilar poyezdi", 5 daq).
ny2.py / compose_ny2C.py / compose_ny2N.py — 2 daqiqalik ranglar/sonlar videolari.
