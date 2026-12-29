"""Edit decision list for the 2026 recap. Edit this file, then run: prep.py -> titles -> render.py -> mix.py

Timeline is on the score's grid: 90 BPM, bar = 8/3 s, beat = 2/3 s, first downbeat at 0.04 s.
src: album index (int) -> work/src/gp/NNN_*, or a path under work/. inp: source seconds. sp: playback speed.
cx, cy: crop centre in the source frame (0..1). zb: crop tightness (1 = full 9:16 cover). z: (start, end) push.
tr: transition into the shot (name, seconds). g: exposure trim. mi: motion-interpolate a 30 fps source. still: a photo, pushed in.
sink: fade the bottom to black between these heights (covers a caption burned into the source).
sr: enhance locally from this input width. even: show every recorded frame once (sp=.5, 60 fps phone clips). poster: (face x, face y, final zoom).
wipe: (x, y, w, h, dy) in source pixels, a printed date to paint out with the clean screen dy px above it.
layers: a photo split into people and a softened backdrop (people's centre x in the source, scale).
"""
BEAT = 2 / 3
def b(bar, beat=0): return round(0.04 + bar * 8 / 3 + beat * BEAT, 4)

FPS, W, H = 30, 1080, 1920
DUR = 113.6
IG = 'src/ig/DeyTX6xRkfR.mp4'
EX = 'src/ex/'          # stills prepared by extras.py
S = []
def s(id, src, t0, t1, inp, sp=1.0, cx=.5, cy=.5, zb=1.0, z=(1.0, 1.06), tr=('cut', 0), **k):
    S.append(dict(id=id, src=src, t0=t0, t1=t1, inp=inp, sp=sp, cx=cx, cy=cy, zb=zb, z=z, tr=tr, **k))

# ---------------------------------------------------------------- ACT 1  royal forum
# hook: royal forum footage only, cut on the beat
s('h_gift', EX+'gift_front.png', 0, b(0, 2), 0, cx=.50, cy=.5, z=(1.02, 1.12), tr=('punch', .24), still=1)          # receiving the memento
s('h_wife', EX+'couple.png', b(0, 2), b(1), 0, z=(1.05, 1.0), tr=('flash', .3), still=1)          # with his wife, real backdrop
s('h_close', IG, b(1), b(1, 1.5), 67.52, sp=1.1, zb=1.58, cx=.575, cy=.362, z=(1.0, 1.05), tr=('punch', .2), sr=480)          # speaking, hand opening towards the hall
s('h_royal', EX+'royal.png', b(1, 1.5), b(1, 2.5), 0, zb=1.25, cx=.505, cy=.42, z=(1.0, 1.07), tr=('punch', .2), still=1)
s('h_hall', 158, b(1, 2.5), b(2), 19.95, sp=1.35, zb=1.95, cx=.415, cy=.63, z=(1.0, 1.06), tr=('whip', .16), sr=480)          # speaking on the hall screen, hand raised
s('a1_walk', IG, b(2), b(3), .55, sp=.9, z=(1.14, 1.02), cy=.42, tr=('flash', .3), mi=1, clean=1, decap=(.60, .82), g=.92)          # "2026." sits above his songkok, never across it
s('a1_arch', 158, b(3), b(3, 2), 11.6, sp=.8, zb=1.12, cy=.5, z=(1.0, 1.06), tr=('xf', .25), g=.95)
s('a1_hall', 158, b(3, 2), b(4), 25.68, sp=.72, zb=1.0, cx=.5, cy=.5, z=(1.0, 1.08), tr=('xf', .25), g=.95)
s('a1_forum', 157, b(4), b(5), 17.0, sp=.5, zb=1.0, cy=.48, cx=.5, z=(1.0, 1.09), tr=('flash', .5), shake=1)
s('a1_panel', 157, b(5), b(5, 2), 6.4, sp=.7, zb=1.15, cx=.62, cy=.55, z=(1.0, 1.05), tr=('xf', .4))
s('a1_royal', IG, b(5, 2), b(5, 3), 28.06, sp=.95, zb=1.08, cx=.64, cy=.40, z=(1.02, 1.08), tr=('xf', .3))
s('a1_q', IG, b(5, 3), b(6, 2), 63.12, sp=1.0, zb=1.25, cx=.52, cy=.42, z=(1.0, 1.05), sr=480, sink=(.64, .805))          # a participant's question to him, in sync with its sound
s('a1_award', EX+'gift_side.png', b(6, 2), b(7), 0, zb=1.10, cx=.53, cy=.46, z=(1.0, 1.10), tr=('flash', .3), still=1)

# ---------------------------------------------------------------- ACT 2  the book
s('a2_ask', 47, b(7), b(8), 7.12, sp=1.0, zb=1.25, cx=.62, cy=.5, z=(1.0, 1.06), tr=('dip', .7), g=.92)
s('a2_write', 52, b(8), b(8, 2), 9.60, sp=.6, zb=1.40, cx=.48, cy=.65, z=(1.0, 1.06), tr=('page', .6))          # PBAKL from here to the Top 10
s('a2_reader', EX+'reader.png', b(8, 2), b(9), 0, zb=1.22, cx=.52, cy=.60, z=(1.0, 1.05), tr=('xf', .3), still=1)
s('a2_seat', 291, b(9), b(9, 2), 3.30, sp=.48, zb=1.0, cx=.5, cy=.5, z=(1.0, 1.03), tr=('page', .5))          # reader in black, seated for an autograph
s('a2_seat2', 290, b(9, 2), b(10), 6.35, sp=1.0, zb=1.05, cx=.45, cy=.476, z=(1.0, 1.05), tr=('xf', .25))
s('a2_meet', 51, b(10), b(10, 1.5), .02, sp=.95, zb=1.18, cx=.56, cy=.50, z=(1.0, 1.05), tr=('leak', .45), seed=18)
s('a2_talk', 55, b(10, 1.5), b(10, 3), 27.45, sp=1.0, zb=1.08, cx=.52, cy=.47, z=(1.0, 1.05), tr=('whip', .2))          # being filmed at the PBAKL booth, speaking, hand moving
s('a2_sign', 53, b(10, 3), b(11), .5, sp=.9, zb=1.1, cy=.55, z=(1.0, 1.05), tr=('xf', .2))
s('a2_shiha', EX+'shiha.png', b(11), b(11, 2), 0, z=(1.0, 1.04), tr=('xf', .3), card=(0.0, 1.0, 455))          # Shiha Zikir with his book, both books whole
s('a2_top', 'src/gp/046_20260602.jpg', b(11, 2), b(12), 0, z=(1.0, 1.02), tr=('page', .5), card=(0.0, 1.0, 246))          # the whole Top 10

# ---------------------------------------------------------------- ACT 3  next generation
s('a3_poster', EX+'poster.png', b(12), b(12, 2), 0, tr=('flash', .3), poster=(.402, .185, 5.4))          # event poster, ends on his face
s('a3_clap', 251, b(12, 2), b(13), 1.6, sp=1.0, zb=1.25, cx=.5, cy=.68, tr=('whip', .2))
s('a3_stage', 248, b(13), b(13, 2), 4.3, sp=1.0, zb=1.85, cx=.60, cy=.575, z=(1.0, 1.05), tr=('punch', .2), sr=480)          # speaking on stage beside Iddin Ramli
s('a3_talk', 249, b(13, 2), b(14, 1), .60, sp=.68, zb=1.58, cx=.455, cy=.565, z=(1.0, 1.04), tr=('whip', .2))
s('a3_b1', EX+'book_fuad.png', b(14, 1), b(14, 2), 0, z=(1.0, 1.05), tr=('punch', .2), still=1)          # guests with his book
s('a3_b2', EX+'book_iddin.png', b(14, 2), b(14, 3), 0, z=(1.0, 1.03), tr=('punch', .2), still=1)
s('a3_b3', EX+'book_keanu.png', b(14, 3), b(15), 0, z=(1.0, 1.05), tr=('punch', .2), still=1)
s('a3_b4', EX+'book_fikry.png', b(15), b(15, 1), 0, z=(1.0, 1.05), tr=('punch', .2), still=1)
s('a3_keanu', 258, b(15, 1), b(15, 2.5), 4.74, sp=1.0, zb=1.52, cx=.668, cy=.50, z=(1.0, 1.04), tr=('whip', .2), sr=480)          # Keanu Azman speaking
s('a3_group', 246, b(15, 2.5), b(16), .02, sp=.95, zb=1.65, cx=.585, cy=.493, z=(1.0, 1.10), tr=('xf', .2), sr=480)          # Keanu Azman shaking his hand on stage

# ---------------------------------------------------------------- ACT 4  media
# wall: one tile per TV Al-Hijrah visit. In the fourth row the wide shot and the camera monitor put his face between the number and the label, so the title covers no face. (src, inp, cx, cy, zb)
WALL = dict(t0=b(16), t1=b(17), step=1 / 6, tiles=[
    (98, .05, .673, .4916, 1.543), (104, 9.0, .66, .47, 2.0), (130, 9.2, .72, .470, 2.0),
    (187, 9.4, .45, .46, 1.7), (124, 8.6, .50, .43, 1.8), (126, 8.8, .52, .44, 1.9),
    (218, 9.0, .55, .49, 2.1), (175, 1.4, .55, .45, 1.6), (178, 2.4, .50, .46, 1.7),
    (119, 5.2, .515, .4516, 2.25), (111, 8.0, .50, .4378, 1.9), (238, 9.6, .52, .44, 1.8),
    (242, 2.1, .48, .455, 1.385), (272, 4.2, .42, .42, 1.3), (276, 5.0, .58, .47, 2.0)])
s('a4_wall', None, b(16), b(17), 0, z=(1.035, 1.0), tr=('flash', .25), wall=1)          # pulls out until the whole wall is in frame
s('a4_hero', 238, b(17), b(18), 1.2, sp=1.0, zb=1.15, cx=.55, cy=.5, z=(1.0, 1.1), tr=('flash', .3))
s('a4_m1', 111, b(18), b(18, 1), 6.0, zb=1.5, cy=.52, z=(1.0, 1.1), tr=('punch', .2))
s('a4_m2', 124, b(18, 1), b(18, 2), 5.74, sp=1.0, zb=1.6, cx=.487, cy=.39, z=(1.0, 1.04), tr=('whip', .16))          # speaking, both hands moving, whole face in frame
s('a4_m3', 103, b(18, 2), b(18, 3), 15.10, sp=1.0, zb=2.10, cx=.392, cy=.441, z=(1.0, 1.05), tr=('punch', .2), sr=540)          # in focus, speaking, face clear
s('a4_m4', 272, b(18, 3), b(19), 3.2, zb=1.35, cx=.42, cy=.42, tr=('whip', .16))
SPLIT = [
    dict(t0=b(19), t1=b(20), bands=[(81, 34.95, .486, .529, 1.35), (305, 47.6, .486, .507, 1.667, 1.0, 648), (279, 9.5, .46, .548, 1.0)]),
    dict(t0=b(20), t1=b(21), bands=[(14, 9.0, .42, .515, 1.25), (70, 11.5, .5, .41, 1.0), (41, 14.65, .54, .70, 1.12)])]          # Awani Pagi and both podcast tiles are framed with room above his head. An optional sixth value sets the speed, a seventh enhances from that width. Selamat Pagi Malaysia: seated and speaking, hands moving, with the second panellist and both hosts, filmed from the studio audience. Fail Mahkamah: speaking, hands moving
s('a4_sp1', None, b(19), b(20), 0, split=0)
s('a4_sp2', None, b(20), b(21), 0, split=1)
s('a4_speak', 84, b(21), b(22), 50.65, sp=1.0, zb=1.10, cx=.545, cy=.546, z=(1.0, 1.03), tr=('flash', .3))          # RESET: he is the one speaking; both men and the camera stay clear of the title

# ---------------------------------------------------------------- ACT 5  beyond the stage
def beat5(id, src, n, inp, length=1, label=None, **k):
    s('a5_' + id, src, b(22, n), b(22, n + length), inp, label=label, **k)
P, WH, C = ('punch', .16), ('whip', .16), ('cut', 0)
beat5('megah',   6,  0, 8.60, 2, 'SMK ALAM MEGAH|Shah Alam', sp=1.0, zb=1.5, cx=.55, cy=.40, z=(1.0, 1.03), tr=('flash', .3))          # speaking on the school stage
beat5('smnyih', 198, 2, 6.6, 1, 'SK SEMENYIH|', zb=1.25, cx=.55, cy=.5, tr=P)
beat5('kvk',     3,  3, .72, 1, 'KOLEJ VOKASIONAL KAJANG|', sp=1.0, zb=1.8, cx=.469, cy=.558, z=(1.0, 1.03), tr=WH, sr=600)          # holding the microphone out to a student
beat5('tkc',   194,  4, 3.3, 1, 'KOLEJ TUNKU KURSHIAH|', zb=1.25, cx=.5, cy=.42, tr=P)
beat5('uis',     9,  5, 37.05, 1, 'UNIVERSITI ISLAM SELANGOR|', sp=1.2, zb=1.5, cx=.47, cy=.606, z=(1.0, 1.04))          # seated on stage, hand moving
beat5('gmi',   207,  6,  .0, 2, 'GERMAN-MALAYSIAN INSTITUTE|', sp=1.0, zb=1.6, cx=.47, cy=.536, z=(1.0, 1.03), tr=WH)          # on stage, arm swinging to the left
beat5('kpt',   228,  8,  .05, 2, 'KEMENTERIAN PENDIDIKAN TINGGI|', zb=1.3, cx=.42, cy=.42, z=(1.0, 1.05), tr=('flash', .4))          # speaking, both hands moving
beat5('posco',  37, 10, 9.0, 1, 'POSCO MALAYSIA|', zb=1.2, cy=.55, tr=P)
beat5('petro', 268, 11, 13.8, 1, 'PETRONAS|Pengerang', zb=1.2, cx=.5, cy=.5, tr=WH)
beat5('mahb',  221, 12, 6.2, 1, 'MALAYSIA AIRPORTS|', zb=1.5, cx=.5, cy=.42, tr=P)
beat5('uthm',  151, 13, 14.2, 1, 'UTHM PAGOH|', zb=1.3, cx=.5, cy=.48)
beat5('uitm',  264, 14, 5.8, 1, 'UiTM SHAH ALAM|', zb=1.6, cx=.52, cy=.52, tr=WH)
beat5('mbpj',   87, 15, 8.9, 1, 'MBPJ WARGA EMAS|', zb=1.15, cy=.55, tr=P)
beat5('jakim', 143, 16, 10.2, 2, 'JAKIM|', sp=.8, zb=1.10, cx=.46, cy=.50, z=(1.0, 1.02), tr=('flash', .3))          # speaking beside his fellow panellist, both in frame
beat5('muar',  137, 18, 14.6, 1, 'PEJABAT KADI DAERAH MUAR|', zb=1.7, cx=.55, cy=.48, tr=P)
beat5('ledang',183, 19, 3.2, 1, 'KOLEJ KOMUNITI LEDANG|', sp=1.2, zb=1.65, cx=.58, cy=.649, z=(1.0, 1.04))          # speaking, hand moving
beat5('lepak',  19, 20, 2.6, 1, 'LEPAK DAN LUAH NGO EMPATI|', zb=1.35, cx=.45, cy=.45, tr=WH)
beat5('usim',  234, 21, .45, 1, 'USIM BOOK FAIR|', sp=1.2, zb=1.35, cx=.63, cy=.579, z=(1.0, 1.03), tr=P)          # speaking, hand moving, the moderator beside him
beat5('picca', 300, 22, 4.90, 1, 'PICCA|', sp=.7, zb=1.55, cx=.544, cy=.546, z=(1.0, 1.04), tr=('flash', .25))          # a student takes his picture with another student, both smiling
beat5('bacc', EX+'nissa.png', 23, 0, 1, 'BACC|', z=(1.0, 1.04), still=1)          # the clinic team at their booth, straightened and centred
beat5('smit',   31, 24, 21.5, 1, 'SMIT PUTRAJAYA|', zb=1.05, cy=.4, tr=P)
beat5('karnival', 210, 25, 1.40, 1, 'KARNIVAL CITRA PENULIS|', sp=1.1, zb=1.10, cx=.545, cy=.475, z=(1.0, 1.03), wipe=(0, 750, 424, 68, 34))          # on stage about his book, hand moving; the date on the screen is painted out
beat5('era',   301, 26, 15.15, 1, 'ERA SARAWAK|', sp=1.2, zb=1.35, cx=.463, cy=.615, z=(1.0, 1.04), tr=P)
beat5('ml',    108, 27, 6.18, 1.5, 'ML STUDIOS|', sp=1.0, z=(1.0, 1.05), tr=WH)
beat5('cheer', 153, 28.5, 4.15, 3.5, None, sp=.95, zb=1.0, cy=.55, z=(1.0, 1.1), tr=('flash', .35))

# ---------------------------------------------------------------- pivot + ACT 6  finale
s('p_back', 295, b(30), b(31), .25, sp=.5, even=1, zb=1.0, cx=.5, cy=.5, z=(1.0, 1.05), tr=('dip', .8), g=.86)          # he pins the microphone and straightens the scarf on another guest, backstage at TV Al-Hijrah
s('p_meet', 63, b(31), b(32), 21.7, sp=.5, zb=1.04, cx=.48, cy=.55, z=(1.0, 1.06), tr=('xf', .8))          # wide enough for his whole head at the left
s('a6_step', 281, b(32), b(33), 11.30, sp=.6, zb=1.5, cx=.50, cy=.667, z=(1.0, 1.05), tr=('leak', .8), seed=65, g=.84)          # Astro Awani: speaking, both hands moving
s('a6_reach', 298, b(33), b(34), 11.0, sp=.5, even=1, zb=1.12, cx=.53, cy=.56, z=(1.0, 1.05), tr=('xf', .6))              # talking with a TKC student, from 0:11 of the clip
s('a6_ask', 38, b(34), b(35), 5.78, sp=.5, even=1, zb=1.6, cx=.632, cy=.505, z=(1.0, 1.05), tr=('xf', .6), g=.84, sr=676)          # Fail Mahkamah: speaking, hands opening, with the two camera monitors in front of the desk
s('a6_sign', 31, b(35), b(36), 56.96, sp=.5, even=1, zb=1.1, cx=.47, cy=.45, z=(1.0, 1.04), tr=('xf', .6))          # SMIT Putrajaya: students gathered round while he signs
s('a6_talk', 5, b(36), b(37), 27.0, sp=.6, zb=1.2, cx=.5, cy=.45, z=(1.0, 1.08), tr=('xf', .6))
s('a6_go', 20, b(37), b(38), .0, sp=.5, even=1, zb=1.3, cx=.56, cy=.62, z=(1.0, 1.05), tr=('leak', .6), seed=70)          # NGO Empati: seated on the floor, speaking with the microphone
s('a6_kurta', EX+'kurta.mp4', b(38), b(39), 0, z=(1.0, 1.0), tr=('xf', .6))          # with a fellow speaker, both in kurta (see extras.kurta)
s('a6_wide', 87, b(39), b(40), 1.0, sp=.6, zb=1.1, cy=.5, z=(1.08, 1.0), tr=('xf', .7))
s('end', 'black', b(40), DUR, 0, tr=('xf', 1.0))
