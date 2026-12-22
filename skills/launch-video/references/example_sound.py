"""Bande son de l'exemple : elle suit les instants de example.html."""
from sound import Mix, accel, times
T = times()
m = Mix(16, bpm=120)
m.drone(0, 7.5, 1.1)
for i in range(7): m.click(i, .45 + .06 * i, .3 * (-1) ** i, release=.5)             # l'aiguille
m.hit(2, .6, -5)
f = T['burstAt']                                                                     # la rafale : un coup sec par plan, de plus en plus fort
for k, n in enumerate(accel(*T['burst'])):
    m.hit(f, .35 + .03 * k, -6 + k % 5, .4 * (-1) ** k, ('perc_impact2', 'bd_fat', 'perc_door', 'bd_gas')[k % 4], .12); f += n / 30
m.riser(f, 2.6, .9); m.suck(f, .4); m.click(7.6, .9, release=.06)                    # tout s'arrête ; seule l'aiguille passe à midi
m.silence(f, 7.595); m.silence(7.72, T["drop"])
m.boom(T["drop"], 1.15); m.subdrop(T["drop"], 1.4, .8); m.groove(8, 14, 'half', .9); m.bassline(8, 14, (29, 25, 27))
m.whoosh(10, .7, .7); m.click(11.5, 1.2); m.whoosh(12, .8, 1, 3000, (.9, -.9)); m.ticks(12.5, 13.4, 22, .9); m.riser(13.75, .9, .4); m.silence(13.78, 14)
m.boom(T["logo"], .95, -3, 1.9); m.drop_in(14.95, .7)
m.render('example.wav')
