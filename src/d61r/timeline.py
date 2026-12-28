# Day 61 "Walang CUT": the order of the video. Run with: .venv/bin/python tools/plan.py d61r
# C(name, day, from, to, captions, shots) a clip with its own sound. V(line, *shots) Steve talking. G(name, seconds, *shots) a pause or an action.
# shots: (start, id): start = None, seconds into the block, or a word of the line ('word' or ('word', nth)). An id ending in ! is a planned still.
# foot=(day, second, speed): footage used under Steve, silent. Every id is one drawing in Scenes.tsx.
# CUT?
G('slate', 1.2, (None, 'slate'), foot=(59, 1453.4, 1))
V('a1', (None, 'eye'), ('buong', 'pov'))
V('a2', (None, 'eat'), ('umiiyak', 'cry'), ('natutulog', 'sleep'), (('rolling', 2), 'rolling'))
G('dead', .5, (None, 'floor!')); V('a3', ('si', 'jeoday'), foot=(59, 1458.0, 0))
V('a4', (None, 'orbit'), ('at', 'logo')); G('title', 1.5, (None, 'title'))
# EDSA
C('lechon', 59, 1457.0, 1461.95, [(1457.2, 1459.3, 'JEO', "Unang tanong ko agad, lechon na ba 'yun?"), (1459.3, 1461.0, 'JEO', 'Ako lang makakain, o kami lahat?')], [(.2, 'clipL'), (2.3, 'clipR')])
V('b1', (None, 'crane'), ('para', 'pig'), ('six', 'skim'), ('isang', 'map'), foot=(59, 1453.2, .8))
V('b2', (None, 'track'), ('tumingin', 'window')); V('b3', (None, 'edsa!')); G('honk', 1.0)
V('b4', (None, 'think'), ('taga', 'island'), ('na', 'alone'), foot=(59, 1453.6, .4))
# 98 PERCENT
V('c1', (None, 'wall'), ('yung', 'off'), ('hati', 'split')); V('c2', (None, 'dark'), ('wala', 'dark2')); V('c3', (None, 'phone'), ('yung', 'flip'))
# PINATAY
V('d1', (None, 'dutch'), ('may', 'live'), ('november', 'plug'), ('inoff', 'pull'), ('online', 'daw'), ('sabi', 'daw2')); V('d2', (None, 'night'), ('may', 'dadback'), ('anak', 'dadclose')); G('tvoff', 1.7, (.25, 'tvoff!'))
# LAHAT MAY SCRIPT
C('gehlee', 59, 1047.4, 1050.45, [(1047.4, 1050.45, 'GEHLEE', "It's a secret. You can't tell Jeo.")], [(None, 'clipG')])
V('e1', (None, 'scripts'), ('akala', 'bubble'), ('alam', 'throwall'), ('siya', 'blank'), foot=(59, 1046.6, 0))
V('e2', (None, 'board'), ('ngayon', 'board2')); V('e3', (None, 'tropa'), ('what', 'cake'))
# KULANG
C('kuya', 59, 976.2, 980.8, [(976.2, 980.8, 'KUYA', 'ang kanyang nanay... at kapatid.')], [(None, 'clipK'), (2.6, 'clipK2')])
V('f1', (None, 'spin'), ('nanay', 'list'), ('sino', 'hole'), foot=(59, 980.6, -4))
V('f2', (None, 'chismis'), ('ewan', 'ewan'), ('pag', 'takes'), ('mas', 'take600')); G('brake', .35, (None, 'brake')); V('f3', (None, 'dolly'), ('pag', 'door'), ('don', 'door2'))
# UNANG DIRECTOR
C('erpat', 59, 1080.8, 1084.0, [(1081.3, 1084.0, 'JEO', "babantayan ko 'yung erpat ko habang namamana siya.")], [(None, 'clipE')])
V('g1', (None, 'lens'), ('bago', 'rack'), ('vlogger', 'vlog')); V('g2', (None, 'camcorder'), ('ikaw', 'cover')); V('g3', (None, 'onelens'), ('ang', 'lenses'), ('walang', 'floorcam'))
G('g_in', .3, (None, 'tilt!')); V('g4'); G('g_hold', .7)
# MAMA
C('mama', 61, 1553.45, 1555.75, [], [(None, 'clipM!')]); C('mamab', 61, 1572.1, 1575.3, [], [(None, 'clipM2!')]); G('ticks', 2.3, (None, 'ticks'))
V('h1', (None, 'walk'), (('para', 1), 'walk2'), ('anak', 'capoff')); V('h2', (None, 'jam')); G('red', .9, (None, 'red!'))
# CUT
C('sino', 61, 1768.9, 1773.17, [(1769.1, 1771.7, 'KUYA', "May isa pang gustong bumati sa 'yo."), (1771.8, 1772.75, 'JEO', 'Sino po?')], [(None, 'clipS'), (2.9, 'clipS2')])
C('dad', 61, 1785.35, 1793.9, [(1785.5, 1787.6, 'DADDY', 'What up, my boy?')], [(None, 'clipD!')])
G('raise', 2.3, (None, 'lights')); V('i1', (None, 'whisper!')); G('dark', 2.2, (.4, 'lightsoff!')); V('i2', (None, 'silhouette!')); G('i_hold', .7)
# NAGBABANTAY
C('bantay', 61, 1850.9, 1858.9, [(1851.0, 1853.6, 'DADDY', 'Andito lang ako palagi.'), (1853.6, 1856.2, 'DADDY', 'Binabantayan kita.'), (1856.3, 1858.9, 'DADDY', 'Akala mo ba, hindi kita nababantayan?')], [(None, 'clipB!')])
V('j0', (None, 'recall'), ('babantayan', 'photo2'), ('si', 'photo3'), foot=(59, 1081.4, 1)); V('j1', (None, 'crowd'), ('iilan', 'windows')); V('j2', (None, 'evicted'), (('yung', 1), 'gate')); V('j3', (None, 'viewers')); V('j4', (None, 'tap!')); G('j_hold', .7)
# PERSONAL
V('k1', (None, 'box'), ('si', 'fave'), (('o', 1), 'deserve'), ('isang', 'word1')); G('buzz', 1.2, (None, 'buzz')); V('k2', (None, 'text!')); G('stare', .9, (None, 'stare!')); V('k3', (None, 'shout'), (('cut', 1), 'palm')); G('black', .6)
# frames a drawing uses by number, outside the running footage: {day: [frame, ...]}
EXTRA = {59: [1078 * 30 + 20, 1457 * 30 + 40, 1458 * 30, 1074 * 30 + 15, 1046 * 30 + 18], 61: [520 * 30 + 15]}
