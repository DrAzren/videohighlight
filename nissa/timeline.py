"""Edit decision list for KLINIK NISSA - THE FINAL SHOWDOWN 2026.

Everything is locked to a 120 BPM grid: 1 beat = 0.5 s = 15 frames, 1 bar = 2 s.
Sources are album items by their chronological number (see work/nissa/album/manifest.json):
  V(n) = video n, P(n) = photo n.

Shot fields
  t      start time on the timeline (s)
  d      duration (s)
  src    ("v", n) | ("p", n) | None (black)
  tin    in-point in the source (s)
  speed  playback speed (0.5 = slow motion; only on 60 fps sources or short moments)
  z      (zoom_start, zoom_end) - slow push/pull across the shot
  focus  (fx, fy) 0..1 point of the source the zoom is centred on
  grade  colour preset (see compose.GRADES)
  tr     transition in: cut | flash | whip | zoom | glitch | dip | dissolve
  fade   dissolve/dip length in seconds
  amp    gain for the clip's own sound (0 = muted)
  freeze (at, ) hold the frame reached `at` seconds into the shot until the shot ends
  rect   (x, y, w, h) 0..1 region of the screen (split screens)
  card   photo shown whole as a framed print over its own blurred backdrop
"""

FPS = 30
W, H = 1080, 1920
BEAT = 0.5
TOTAL = 168.0

# chapter boundaries (s) - all on bar lines
CH = dict(open=0, team=12, blackout=26, nemesis=44, recall=46, enigma=56, piece=66,
          betrayal=76, nightfall=92, minigames=104, beyond=120, family=142, endcard=162, end=168)

SHOTS = []
_OFF = 0.0


def S(t, d, src=None, tin=0.0, **kw):
    s = dict(t=float(t) + _OFF, d=float(d), src=src, tin=float(tin), speed=1.0, z=(1.0, 1.06),
             focus=(0.5, 0.5), grade="punch", tr="cut", fade=0.0, amp=0.0, freeze=None,
             rect=None, card=False)
    s.update(kw)
    SHOTS.append(s)
    return s


def V(n):
    return ("v", n)


def P(n):
    return ("p", n)


# ---------------------------------------------------------------- 01 THE BEGINNING 0-12
S(0.0, 2.0, None)
S(2.0, 2.1, V(9), 0.05, speed=0.5, grade="open", tr="dip", fade=0.9, z=(1.0, 1.08))      # villa, wide
S(4.0, 1.1, V(8), 3.2, grade="open", tr="dip", fade=0.35, z=(1.04, 1.1))                  # pool + sign
S(5.0, 1.0, V(10), 1.0, speed=0.5, grade="open", tr="dip", fade=0.3, z=(1.0, 1.08))      # boy at waterfall
S(6.0, 3.0, V(12), 0.2, speed=0.5, grade="open", tr="flash", z=(1.12, 1.0))               # title bed: football lawn
S(9.0, 1.0, V(1), 0.05, grade="warm", tr="whip", z=(1.0, 1.06))                           # peace signs
S(10.0, 1.0, V(2), 3.5, grade="warm", z=(1.0, 1.06))                                      # setting up, smiling
S(11.0, 1.0, V(20), 5.2, grade="warm", z=(1.0, 1.1))                                      # staff gathering

# ---------------------------------------------------------------- 02 THE TEAM 12-26
S(12.0, 2.0, V(20), 0.2, tr="flash", z=(1.1, 1.0), focus=(0.45, 0.35))                    # game master briefing
S(14.0, 1.0, V(20), 6.2, z=(1.0, 1.06))                                                   # staff listening
S(15.0, 1.0, V(21), 3.5, z=(1.0, 1.08))                                                   # team on the lawn
S(16.0, 1.0, V(22), 7.7, z=(1.08, 1.0))                                                   # hands on heads
S(17.0, 1.0, V(19), 0.4, tr="whip", z=(1.0, 1.08))                                        # team draw laptop
S(18.0, 1.5, V(19), 14.0, z=(1.0, 1.1), amp=0.5)                                          # watching the draw
S(19.5, 0.5, V(36), 1.1, z=(1.05, 1.12), focus=(0.6, 0.3))                                # grin at laptop
S(20.0, 2.0, V(38), 0.3, tr="glitch", z=(1.25, 1.4), focus=(0.48, 0.38))                  # TEAM A vs TEAM B on screen
S(22.0, 2.0, V(37), 0.2, tr="whip", rect=(0, 0, 1, 1 / 3), z=(1.0, 1.05))                 # split: huddle
S(22.0, 2.0, V(37), 3.9, rect=(0, 1 / 3, 1, 1 / 3), z=(1.0, 1.05), focus=(0.5, 0.42))     # split: huddle 2
S(22.0, 2.0, V(43), 9.0, rect=(0, 2 / 3, 1, 1 / 3), z=(1.0, 1.05), focus=(0.65, 0.44))    # split: laughing
S(24.0, 2.0, V(47), 4.8, tr="zoom", z=(1.0, 1.1), amp=0.45)                               # everyone moving

# ---------------------------------------------------------------- 03 OPERATION BLACKOUT 26-44
S(26.0, 3.0, V(29), 1.0, tr="flash", grade="tense", z=(1.0, 1.1))                         # title bed: huddle
S(29.0, 1.0, V(23), 0.5, grade="tense", tr="glitch", z=(1.0, 1.08))                       # pens on paper
S(30.0, 1.0, V(24), 0.2, grade="tense", z=(1.0, 1.1), focus=(0.5, 0.35))                  # concentration
S(31.0, 1.0, V(24), 5.6, grade="tense", z=(1.0, 1.08), focus=(0.55, 0.4))                 # studying the clue
S(32.0, 0.5, V(27), 2.0, grade="tense", z=(1.04, 1.1), focus=(0.5, 0.45))                 # writing
S(32.5, 0.5, V(25), 3.2, grade="tense", z=(1.04, 1.1))                                    # head down
S(33.0, 1.0, V(26), 2.2, grade="tense", z=(1.0, 1.08), focus=(0.5, 0.5))                  # two heads together
S(34.0, 1.0, V(32), 1.6, grade="tense", z=(1.08, 1.0))                                    # team wide
S(35.0, 0.5, V(31), 0.3, grade="tense", z=(1.0, 1.08))                                    # hands on sheets
S(35.5, 0.5, V(28), 0.3, grade="tense", z=(1.05, 1.15), focus=(0.75, 0.82))               # head in hand
S(36.0, 2.5, V(30), 2.0, grade="tense", z=(1.0, 1.12), focus=(0.6, 0.3), freeze=(1.2,),
  amp=0.5)                                                                                 # stress + laughter, freeze
S(38.5, 0.5, V(31), 2.4, grade="tense", z=(1.0, 1.1))                                     # from above
S(39.0, 1.0, V(29), 6.2, grade="tense", z=(1.0, 1.12))                                    # last huddle
S(40.0, 1.0, V(35), 1.4, tr="flash", z=(1.0, 1.08), amp=0.5)                              # rush to hand in
S(41.0, 1.5, V(34), 6.3, z=(1.0, 1.1), focus=(0.4, 0.5), amp=0.9)                         # arms up
S(42.5, 0.75, V(34), 10.4, z=(1.05, 1.15), focus=(0.6, 0.5), amp=0.9)                     # jump for joy
S(43.25, 0.75, V(35), 11.4, z=(1.0, 1.1), focus=(0.4, 0.45), amp=0.7)                     # victory dance

# ---------------------------------------------------------------- 04 PROJECT NEMESIS 44-76
# (day-1 footage only: the day-2 games in blue jerseys are a separate chapter)
S(44.0, 2.0, V(38), 19.5, tr="glitch", grade="tense", z=(1.0, 1.15))                      # title bed: the rules
# Trial 01 - The Recall Protocol
S(46.0, 2.0, V(38), 15.2, tr="flash", z=(1.15, 1.3), focus=(0.3, 0.42))                   # memory grid + countdown
S(48.0, 1.0, V(44), 0.3, z=(1.0, 1.08))                                                   # contestants called up
S(49.0, 1.0, V(42), 1.5, z=(1.2, 1.3), focus=(0.6, 0.42))                                 # facing the screen
S(50.0, 1.5, V(44), 15.6, speed=0.5, z=(1.0, 1.1), focus=(0.6, 0.4))                      # thinking hard
S(51.5, 1.0, V(42), 4.8, z=(1.25, 1.4), focus=(0.6, 0.4))                                 # recalling
S(52.5, 1.5, V(44), 18.6, z=(1.05, 1.18), focus=(0.55, 0.4))                              # hand on chin
S(54.0, 1.0, V(40), 1.0, z=(1.0, 1.1))                                                    # next pair
S(55.0, 1.0, V(44), 31.3, z=(1.0, 1.1), focus=(0.5, 0.4))                                 # still thinking
# Trial 02 - Project Enigma (the paper-slip game on the lawn, 17:28-17:37)
S(56.0, 2.0, V(43), 16.2, tr="flash", z=(1.0, 1.15), focus=(0.5, 0.45))                   # the slips
S(58.0, 1.0, V(43), 1.4, z=(1.0, 1.1))                                                    # around the table
S(59.0, 1.5, V(45), 12.4, z=(1.0, 1.12), focus=(0.45, 0.4))                               # slip in hand
S(60.5, 1.0, V(45), 14.5, z=(1.0, 1.1))                                                   # open palm
S(61.5, 1.0, V(45), 15.7, z=(1.0, 1.1))                                                   # choosing a slip
S(62.5, 1.5, V(45), 8.6, z=(1.0, 1.1), focus=(0.55, 0.4), amp=0.8)                        # thumbs up
S(64.0, 1.0, V(45), 4.5, z=(1.0, 1.1), focus=(0.5, 0.4), amp=0.8)                         # applause
S(65.0, 1.0, V(45), 6.0, z=(1.0, 1.08), amp=0.7)                                          # a little hop
# Trial 03 - The Final Piece
S(66.0, 2.0, V(49), 3.4, speed=0.75, tr="flash", z=(1.0, 1.12))                           # puzzle, top down
S(68.0, 1.0, V(48), 0.3, z=(1.0, 1.1))                                                    # placing pieces
S(69.0, 1.0, V(46), 22.6, speed=1.8, z=(1.0, 1.1), focus=(0.5, 0.6))                      # fast hands
S(70.0, 1.5, V(46), 13.9, z=(1.0, 1.12), focus=(0.6, 0.3))                                # frustration
S(71.5, 1.0, V(49), 7.0, z=(1.08, 1.0))                                                   # nearly there
S(72.5, 0.5, V(48), 2.4, z=(1.05, 1.12))                                                  # one more piece
S(73.0, 0.5, V(46), 27.5, speed=1.5, z=(1.05, 1.12), focus=(0.5, 0.6))                    # racing
S(73.5, 1.0, V(46), 29.4, z=(1.0, 1.1), focus=(0.5, 0.55))                                # last pieces
S(74.5, 1.5, V(46), 0.8, z=(1.0, 1.1), focus=(0.55, 0.3), amp=0.4)                        # smiles

# ---------------------------------------------------------------- 05 PSYCHOLOGY BETRAYAL 76-92
# the midnight pool game: is there a bean in the hand, or not?
S(76.0, 3.0, V(74), 1.0, speed=0.5, tr="dip", fade=0.25, grade="pool", z=(1.0, 1.12),
  focus=(0.55, 0.5))                                                                       # title bed: the closed fist
S(79.0, 1.5, V(73), 7.4, grade="pool", z=(1.28, 1.38), focus=(0.6, 0.68))                   # fist over the bowl
S(80.5, 1.5, V(72), 8.6, grade="pool", z=(1.4, 1.55), focus=(0.72, 0.66))                   # holding her nerve
S(82.0, 1.5, V(75), 144.0, grade="pool", z=(1.15, 1.3), focus=(0.3, 0.5))                 # the read
S(83.5, 1.25, V(75), 44.6, grade="pool", z=(1.15, 1.25), focus=(0.3, 0.5))                # talking it through
S(84.75, 1.25, V(74), 20.3, grade="pool", rect=(0, 0, 1, 0.5), z=(1.3, 1.4), focus=(0.55, 0.55))   # split: the fist
S(84.75, 1.25, V(75), 145.3, grade="pool", rect=(0, 0.5, 1, 0.5), z=(1.2, 1.3), focus=(0.3, 0.5))  # split: the guesser
S(86.0, 2.0, V(74), 23.2, speed=0.5, grade="pool", tr="dip", fade=0.2, z=(1.15, 1.35),
  focus=(0.6, 0.55))                                                                       # the reveal
S(88.0, 1.5, V(74), 24.3, tr="flash", grade="poolwarm", z=(1.1, 1.2), focus=(0.45, 0.55), amp=1.0)   # the cheer
S(89.5, 1.5, V(75), 147.1, grade="poolwarm", z=(1.0, 1.1), amp=1.0)                       # got it right!
S(91.0, 1.0, V(75), 148.9, grade="poolwarm", z=(1.0, 1.08), focus=(0.9, 0.3), amp=0.9)    # on her feet

# ---------------------------------------------------------------- 06 THE NIGHTFALL PROTOCOL 92-104
S(92.0, 3.0, V(70), 22.0, grade="night", tr="dip", fade=0.5, z=(1.0, 1.1))                # title bed: the circle
S(95.0, 2.0, V(70), 3.0, grade="night", z=(1.0, 1.1))                                     # the narrator
S(97.0, 2.0, V(70), 56.6, grade="night", z=(1.0, 1.12))                                   # eyes closed
S(99.0, 2.0, V(70), 46.0, grade="night", z=(1.0, 1.15), focus=(0.5, 0.4))                 # peeking out
S(101.0, 1.5, V(70), 10.0, grade="night", z=(1.0, 1.08))                                  # walking the circle
S(102.5, 1.5, V(70), 63.6, grade="night", z=(1.1, 1.0))                                   # wide

# ---------------------------------------------------------------- 07 DAY 02 - THE MINI GAMES 104-120
# the game master's own bean games on the second morning (everyone in the blue jerseys)
S(104.0, 2.0, V(93), 1.0, tr="flash", z=(1.0, 1.15))                                      # title bed: sorting beans
S(106.0, 1.0, P(83), z=(1.25, 1.05), focus=(0.5, 0.5))                                    # jelly beans
S(107.0, 1.0, V(84), 20.8, z=(1.0, 1.1), focus=(0.5, 0.5))                                # how many in the jar?
S(108.0, 1.0, V(87), 0.3, z=(1.0, 1.1), focus=(0.5, 0.35))                                # jar + little one
S(109.0, 1.0, V(85), 37.2, z=(1.0, 1.1))                                                  # group around the jar
S(110.0, 1.5, V(86), 12.3, z=(1.0, 1.08), amp=1.0)                                        # he got it!
S(111.5, 1.0, V(92), 15.2, tr="whip", z=(1.0, 1.15), focus=(0.55, 0.4))                   # which colour? the bluff
S(112.5, 1.0, V(89), 4.4, z=(1.0, 1.1), focus=(0.5, 0.4))                                 # the guess
S(113.5, 1.0, V(90), 10.6, z=(1.05, 1.2), focus=(0.42, 0.5))                              # open hand
S(114.5, 1.5, V(92), 18.7, z=(1.0, 1.1), focus=(0.6, 0.35), amp=1.0)                      # big laugh
S(116.0, 1.0, V(94), 5.2, tr="whip", z=(1.0, 1.1))                                        # memory beans
S(117.0, 1.0, V(94), 42.5, speed=1.3, z=(1.0, 1.06))                                      # the dash
S(118.0, 1.0, V(94), 56.6, z=(1.0, 1.12))                                                 # rebuilding from memory
S(119.0, 1.0, V(87), 15.6, z=(1.0, 1.1), focus=(0.4, 0.45), amp=0.9)                      # cheers

_OFF = 16.0     # the chapters below were laid out before the mini-games chapter was added

# ---------------------------------------------------------------- 08 BEYOND THE COMPETITION 120-142 (times below + 16 s)
S(104.0, 2.0, V(7), 0.2, grade="warm", tr="flash", z=(1.0, 1.08))                         # football, villa
S(106.0, 1.0, V(12), 1.6, speed=0.5, grade="warm", z=(1.0, 1.08))                         # the kick
S(107.0, 1.0, V(9), 4.9, grade="warm", z=(1.0, 1.1))                                      # little one + ball
S(108.0, 1.0, V(47), 8.6, grade="warm", z=(1.0, 1.08), amp=0.5)                           # dancing
S(109.0, 1.0, V(6), 3.0, grade="warm", z=(1.0, 1.08))                                     # sandwich team
S(110.0, 1.0, V(5), 5.2, grade="warm", z=(1.0, 1.1), focus=(0.55, 0.4))                   # smiling over sandwiches
S(111.0, 0.5, V(11), 4.6, grade="warm", z=(1.0, 1.1))                                     # tray
S(111.5, 1.0, V(15), 15.9, grade="warm", z=(1.0, 1.08), focus=(0.5, 0.35), amp=0.6)       # thumbs up
S(112.5, 0.5, V(16), 0.2, grade="warm", z=(1.0, 1.1))                                     # slice
S(113.0, 1.0, V(13), 0.3, grade="warm", z=(1.0, 1.08))                                    # carrom
S(114.0, 1.0, V(5), 18.8, grade="warm", z=(1.0, 1.12), focus=(0.5, 0.75))                 # poolside smile
S(115.0, 1.0, V(10), 3.0, speed=0.5, grade="warm", z=(1.0, 1.08))                         # waterfall
S(116.0, 1.0, V(65), 0.8, grade="warm", tr="whip", z=(1.0, 1.1))                          # the grill
S(117.0, 1.0, V(51), 17.4, grade="warm", z=(1.0, 1.08))                                   # fanning the coals
S(118.0, 1.0, V(60), 7.3, grade="warm", z=(1.0, 1.1), focus=(0.5, 0.45))                  # mixing drinks
S(119.0, 0.5, V(61), 3.2, grade="warm", z=(1.0, 1.1))                                     # platters
S(119.5, 1.0, V(62), 1.5, grade="warm", z=(1.0, 1.1), focus=(0.4, 0.45), amp=0.5)         # laughing, ladle
S(120.5, 1.0, V(55), 22.9, grade="warm", z=(1.0, 1.08))                                   # the spread
S(121.5, 1.0, V(66), 17.8, grade="warm", z=(1.0, 1.1), focus=(0.5, 0.4))                  # pointing at camera
S(122.5, 1.0, V(57), 3.3, grade="warm", z=(1.0, 1.08))                                    # peace, little one
S(123.5, 0.5, V(53), 1.0, grade="warm", z=(1.0, 1.1))                                     # pool table
S(124.0, 1.0, V(67), 3.2, grade="warm", z=(1.0, 1.1))                                     # selfie at the barbecue
S(125.0, 1.0, P(78), grade="warm", z=(1.0, 1.1), focus=(0.45, 0.6))                       # breakfast together

# ---------------------------------------------------------------- 09 ONE TEAM, ONE FAMILY 142-162 (times below + 16 s)
S(126.0, 3.0, V(118), 18.0, speed=0.5, grade="gold", tr="flash", z=(1.0, 1.1), amp=0.7)   # everyone, arms up
S(129.0, 1.5, V(98), 6.4, speed=0.6, grade="gold", tr="dissolve", fade=0.4, z=(1.0, 1.08))  # a gift
S(130.5, 0.75, P(149), grade="gold", card=True, tr="flash")
S(131.25, 0.75, P(143), grade="gold", card=True, tr="flash")
S(132.0, 1.5, V(123), 6.6, grade="gold", z=(1.0, 1.1), focus=(0.45, 0.45), amp=0.8)       # dance of joy
S(133.5, 0.75, P(155), grade="gold", card=True, tr="flash")
S(134.25, 0.75, P(130), grade="gold", card=True, tr="flash")
S(135.0, 1.5, V(114), 16.6, grade="gold", z=(1.0, 1.12), focus=(0.5, 0.6))                # little ones, gift bags
S(136.5, 0.75, P(115), grade="gold", card=True, tr="flash")
S(137.25, 0.75, P(109), grade="gold", card=True, tr="flash")
S(138.0, 1.5, V(158), 13.6, speed=0.6, grade="gold", z=(1.3, 1.42), focus=(0.5, 0.85), amp=0.6)  # laughter
S(139.5, 1.0, V(146), 8.2, grade="gold", z=(1.0, 1.1))                                    # peace signs
S(140.5, 3.9, V(164), 4.0, grade="gold", tr="dissolve", fade=0.5, z=(1.0, 1.22),
  focus=(0.5, 0.56), amp=0.9)                                                              # the whole team waves
S(144.0, 2.6, P(163), grade="gold", card=True, tr="flash")                                 # the group photograph
S(146.0, 6.0, None, tr="dissolve", fade=0.6)                                               # end card on black

SHOTS.sort(key=lambda s: (s["t"], 0 if s["rect"] is None else 1))


def check():
    """Full-frame shots must tile the timeline with no gaps."""
    full = [s for s in SHOTS if s["rect"] is None]
    t = 0.0
    for s in full:
        if s["t"] - t > 1e-6 and not any(x["rect"] and x["t"] <= t < x["t"] + x["d"] for x in SHOTS):
            raise SystemExit(f"gap before t={s['t']} (covered until {t})")
        t = max(t, s["t"] + s["d"])
    for s in SHOTS:
        if s["rect"]:
            t = max(t, s["t"] + s["d"])
    assert abs(t - TOTAL) < 1e-6 or t >= TOTAL, t
    return True


if __name__ == "__main__":
    check()
    used = sorted({s["src"][1] for s in SHOTS if s["src"] and s["src"][0] == "v"})
    ph = sorted({s["src"][1] for s in SHOTS if s["src"] and s["src"][0] == "p"})
    print(len(SHOTS), "shots;", len(used), "videos;", len(ph), "photos; total", TOTAL, "s")
