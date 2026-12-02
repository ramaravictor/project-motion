# Diorama per era + animasi loop. Dipakai: exec(pk_lib) lalu exec(file ini), lalu BUILD[tag]().
mat("red", "#C8372D"); mat("track", "#B5533A"); mat("yellow", "#F2C14E"); mat("black", "#1B1A17")

def crowd_mix(main, other=None, a=None, b=None, gap=.04):
    def f(th, k, i):
        if hsh(i, k, 5) < gap: return None
        if other and a < th < b: return other if hsh(i, k) < .8 else 'white'
        return main if hsh(i, k) < .78 else 'white'
    return f

def team(sc, pfx, key, pts, gk=None):
    pl = [player(sc, f"{pfx} {key} {j}", key, x, y) for j, (x, y) in enumerate(pts)]
    return pl

def b1919():
    sc = new_scene("PK 1919"); B = Builder(sc); base_and_pitch(B)
    for i in range(46):
        x = -5.8 + 11.6 * i / 45
        for y in (-3.9, 3.9): B.box('wood', (x, y, .35), (.07, .07, .5))
    for y in (-3.9, 3.9): B.box('wood', (0, y, .52), (11.6, .05, .05))
    for x in (-5.8, 5.8): B.box('wood', (x, 0, .52), (.05, 7.8, .05))
    for k in range(3):
        B.box('wood', (0, 4.7 + k * .4, .25 + k * .25), (5, .4, .5 + k * .5))
    B.box('roof', (0, 5.1, 2.1), (5.6, 1.8, .1))
    for (x, y, s) in [(-7.4, 1.5, 1), (-7, -2.6, .8), (7.3, 2.3, 1.1), (6.9, -1.8, .85), (-5.5, 6.3, .9), (5.8, 6.1, 1), (-2, -6.8, .7), (3.4, -6.6, .9)]:
        B.cyl('wood', .12 * s, .12 * s, 1 * s, (x, y, .5 * s), seg=8); B.cyl('leaf', .9 * s, 0, 2.2 * s, (x, y, 2.1 * s), seg=7)
    for i in range(60):
        if hsh(i, 1) < .5: B.box(('white' if hsh(i, 2) < .5 else 'navy') + '#' + str(i % 24), (-5.4 + i * .185, -4.35 - hsh(i, 3) * .5, .45), (.13, .13, .42))
    B.done(); cam(sc, "PK 1919 Cam", *STD)
    pl = team(sc, "1919", 'navy', [(-3, -1), (-1.4, .8), (-.4, -1.6), (1.2, .4)]) + team(sc, "1919", 'white', [(2.6, -.8), (2, 1.8), (3.8, .6)])
    return sc, pass_play(pl, ball(sc, "1919 bola"), [0, 1, 2, 3, 1]), {}

def b1937():  # Sriwedari, Solo: stadion kecil berlintasan, tribun rendah
    sc = new_scene("PK 1937"); B = Builder(sc); base_and_pitch(B)
    B.cyl('track', 7.6, 7.6, .08, (0, 0, .1), seg=96, sx=1, sy=.66)
    B.box('pitch', (0, 0, .125), (10.4, 6.6, .1))
    bowl(B, 3, crowd_mix('navy', 'red', .1 * math.pi, .9 * math.pi, gap=.25), lights=False, a0=8, b0=5.6)
    B.box('roof', (0, 7.8, 2.2), (6, 1.6, .12)); B.box('white', (0, 7.8, 1.1), (6, .2, 2.1))
    B.done(); cam(sc, "PK 1937 Cam", *STD)
    pl = team(sc, "1937", 'blue', [(-3, -1), (-1.4, .8), (-.4, -1.6), (1.2, .4)]) + team(sc, "1937", 'red', [(2.6, -.8), (2, 1.8), (3.8, .6)])
    return sc, pass_play(pl, ball(sc, "1937 bola"), [0, 2, 1, 3, 0]), dict(R=27, H=22)

def b1985():  # Senayan: PSMS menang adu penalti
    sc = new_scene("PK 1985"); B = Builder(sc); base_and_pitch(B)
    bowl(B, 8, crowd_mix('blue', 'green', .55 * math.pi, 1.15 * math.pi))
    B.done(); cam(sc, "PK 1985 Cam", *STD)
    kick = player(sc, "1985 kicker", 'green', 2.7, 0); keep = player(sc, "1985 keeper", 'yellow', 4.6, 0)
    wait = team(sc, "1985", 'blue', [(0, -1), (0, -.5), (0, 0), (0, .5)]) + team(sc, "1985", 'green', [(0, 1.2), (0, 1.7), (0, 2.2)])
    return sc, penalty_play(kick, keep, ball(sc, "1985 bola"), celeb=wait[4:]), {}

def bsenayan():  # 1986 & 1995: Senayan biru, piala, gol
    sc = new_scene("PK 1995"); B = Builder(sc); base_and_pitch(B)
    bowl(B, 8, crowd_mix('blue'))
    B.cyl('gold', .45, .3, .2, (-6.2, -3.6, .3)); B.cyl('gold', .1, .1, .5, (-6.2, -3.6, .65)); B.cyl('gold', .6, .25, .7, (-6.2, -3.6, 1.25))
    B.done(); cam(sc, "PK 1995 Cam", *STD)
    pl = team(sc, "1995", 'blue', [(-1, -1), (.6, .9), (1.8, -1.4), (3.1, .3)]) + team(sc, "1995", 'yellow', [(2.4, 1.6), (3.8, -.8)])
    keep = player(sc, "1995 keeper", 'black', 4.7, 0); bl = ball(sc, "1995 bola"); pp = pass_play(pl[:4], bl, [0, 1, 2, 3])
    def pose(i, ph):
        pp(i, ph)
        if ph > .75:  # tembakan terakhir masuk gawang
            u = ease((ph - .75) / .25); A = pl[3].location; bl.location = (A.x + (5.05 - A.x) * u, A.y * (1 - u) + .3 * u, .15 + .3 * math.sin(math.pi * u))
        keep.location.y = -.5 * ease(max(0, (ph - .8) / .1)) if ph < .95 else 0
    return sc, pose, {}

def b2014():  # Gelora Sriwijaya Palembang: adu penalti vs Persipura, Persib menang
    sc = new_scene("PK 2014"); B = Builder(sc); base_and_pitch(B)
    bowl(B, 7, crowd_mix('blue', 'red', .55 * math.pi, .95 * math.pi), roof=False)
    for th in [i / 40 * math.tau for i in range(40)]:
        if math.sin(th) > .2: B.box('red', (9.6 * math.cos(th), 7.4 * math.sin(th), 3.0), (.9, .9, .1), math.atan2(7.4 * math.cos(th), -9.6 * math.sin(th)))
    B.done(); cam(sc, "PK 2014 Cam", *STD)
    kick = player(sc, "2014 kicker", 'blue', 2.7, 0); keep = player(sc, "2014 keeper", 'black', 4.6, 0)
    wait = team(sc, "2014", 'blue', [(0, -1), (0, -.5), (0, 0), (0, .5)]) + team(sc, "2014", 'red', [(0, 1.2), (0, 1.7), (0, 2.2)])
    return sc, penalty_play(kick, keep, ball(sc, "2014 bola"), celeb=wait[:4] + [kick]), {}

def b2024():  # Gelora Bangkalan: gol, final leg 2 vs Madura United
    sc = new_scene("PK 2024"); B = Builder(sc); base_and_pitch(B)
    bowl(B, 5, crowd_mix('red', 'blue', .2 * math.pi, .45 * math.pi, gap=.1), a0=6.6, b0=4.5)
    B.done(); cam(sc, "PK 2024 Cam", *STD)
    pl = team(sc, "2024", 'blue', [(-1, -1), (.6, .9), (1.8, -1.4), (3.1, .3)]) + team(sc, "2024", 'red', [(2.4, 1.6), (3.8, -.8), (0, 2)])
    keep = player(sc, "2024 keeper", 'yellow', 4.7, 0); bl = ball(sc, "2024 bola"); pp = pass_play(pl[:4], bl, [0, 1, 2, 3])
    def pose(i, ph):
        pp(i, ph)
        if ph > .75:
            u = ease((ph - .75) / .25); A = pl[3].location; bl.location = (A.x + (5.05 - A.x) * u, A.y * (1 - u) - .3 * u, .15 + .3 * math.sin(math.pi * u))
        keep.location.y = .5 * ease(max(0, (ph - .8) / .1)) if ph < .95 else 0
    return sc, pose, {}

def bgbla():  # GBLA sekarang: atap, lima bintang berputar, passing
    sc = new_scene("PK GBLA"); B = Builder(sc); base_and_pitch(B)
    bowl(B, 9, crowd_mix('blue', gap=.03), lights=False, roof=True)
    B.done(); cam(sc, "PK GBLA Cam", (0, -27, 23), (0, .6, 1.2))
    stars = []
    for j in range(5):
        Bs = Builder(sc); Bs.star('gold', (0, 0, 0), r=.62, depth=.2); o = list(Bs.done().values())[0]; stars.append(o)
    pl = team(sc, "gbla", 'blue', [(-3, -1), (-1.4, .8), (-.4, -1.6), (1.2, .4), (2.6, 1.4)]) + team(sc, "gbla", 'red', [(2.6, -.8), (3.8, .6), (.4, 2)])
    pp = pass_play(pl, ball(sc, "gbla bola"), [0, 1, 2, 3, 4, 3, 1])
    def pose(i, ph):
        pp(i, ph)
        for j, o in enumerate(stars):
            o.location = (-3.2 + j * 1.6, 0, 7.2 + (.5 if j == 2 else 0) + .25 * math.sin(2 * math.pi * (ph + j * .2)))
            o.rotation_euler = (math.pi / 2, 0, .5 * math.sin(2 * math.pi * (ph + j * .15)))
    return sc, pose, dict(R=27, H=23, look=(0, .6, 1.2))

BUILD = dict(b1919=b1919, b1937=b1937, b1985=b1985, b1995=bsenayan, b2014=b2014, b2024=b2024, bgbla=bgbla)
def run(*tags):
    for t in tags:
        sc, pose, kw = BUILD['b' + t]()
        orbit(sc, t, pose=pose, swing=10, **kw)
