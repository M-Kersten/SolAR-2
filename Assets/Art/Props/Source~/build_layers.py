# The printed poster in layers: every shape becomes a white-on-black mask of 1440 x 1560 in the current folder (uses macOS' sips)
import math,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
W,H=480,520; cx,cy=318,176
rays=''.join('M%d %d L%.1f %.1f L%.1f %.1f Z '%(cx,cy,cx+800*math.cos(a),cy+800*math.sin(a),cx+800*math.cos(a+.075),cy+800*math.sin(a+.075)) for a in [i*math.pi/20 for i in range(40)])
L={
'rays':f'<path d="{rays}"/>',
'halo':f'<circle cx="{cx}" cy="{cy}" r="78"/>',
'sun':f'<circle cx="{cx}" cy="{cy}" r="47"/>',
'phobos':'<path d="M72 62q8-13 25-9 16 1 18 14 5 9-6 15-11 9-23 4-15 0-17-10-5-7 3-14z"/>',
'deimos':'<path d="M156 40q7-5 12 1 5 5 0 10-7 4-11-1-5-5-1-10z"/>',
'far':'<path d="M0 236 L26 222 48 224 60 212 92 212 104 226 140 230 H360 L378 220 404 219 412 206 446 206 456 220 480 224 V520 H0z"/>',
'mons':'<path d="M-20 268 Q70 236 128 176 Q150 152 172 146 L184 152 198 150 210 145 Q232 152 256 180 Q312 240 420 262 L500 270 V520 H-20z"/>',
'monsdark':'<path d="M210 145 Q232 152 256 180 Q312 240 420 262 L500 270 V520 H262 Q276 420 246 330 Q232 280 238 244 Q226 214 222 186 Q212 170 210 145z"/>',
'gullies':'<path d="M176 156q-10 40-44 84l-8 0q36-46 46-86zM196 156q2 44-14 98l-7 0q14-54 14-98zM150 178q-22 34-58 66l-8-1q36-30 58-66zM206 170q12 40 8 90l-6 0q2-46-6-88z"/>',
'mesa':'<path d="M0 300 L40 296 52 276 118 274 128 288 164 291 176 306 230 312 H330 L342 296 366 293 374 274 452 272 462 290 480 292 V520 H0z"/>',
'mesadark':'<path d="M92 274 L118 274 128 288 164 291 176 306 230 312 Q206 330 200 372 L118 372 Q124 326 104 300zM426 272 L452 272 462 290 480 292 480 520 450 520 Q452 320 430 296z"/>',
'strata':'<path d="M44 290l84-1 2 4-88 1zM30 304l138-1 4 4-146 2zM370 286l90 0 2 4-94 0zM350 302l130-1v5l-134 0z"/>',
'dune':'<path d="M0 346 Q70 322 150 336 Q236 352 300 338 Q392 318 480 340 V520 H0z"/>',
'dunedark':'<path d="M150 336 Q236 352 300 338 Q340 330 380 329 Q330 352 300 392 Q250 372 200 380 Q190 350 150 336z"/>',
'front':'<path d="M0 372 Q90 350 196 368 Q300 386 480 362 V520 H0z"/>',
'rocket':'<path d="M396 344q-13-54 13-96 26 42 13 96z"/>',
'rocketdark':'<path d="M409 248q26 42 13 96h-9q8-52-4-96z"/>',
'nose':'<path d="M400.500 268q2-11 8.500-20 6.500 9 8.500 20q-8 3-17 0z"/>',
'rocketred':'<path d="M396 316l-15 34 17-8zM422 316l15 34-17-8zM405 322h8v30h-8z"/>',
'window':'<circle cx="409" cy="288" r="6.500"/>',
'walker':'<path d="M96 344q-1-8 2-10 0-7 6-7t6 7q3 2 2 10l-1 1 1 17h-5l-2-12-2 12h-5l1-17z"/><path d="M144 350q-1-7 2-9 0-6 5-6t5 6q3 2 2 9l-1 1 1 15h-4l-2-11-2 11h-5l1-15z"/>',
'visor':'<ellipse cx="105.500" cy="331.500" rx="3.300" ry="2.600"/><ellipse cx="152.500" cy="339" rx="2.700" ry="2.200"/>',
}
def make(item):
    n,s=item
    open(n+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*3}" height="{H*3}" viewBox="0 0 {W} {H}"><path d="M0 0h{W}v{H}H0z"/><g fill="#fff">{s}</g></svg>')
    subprocess.run(['sips','-s','format','png',n+'.svg','--out',n+'.png'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=30)
with ThreadPoolExecutor(6) as p: list(p.map(make,L.items()))
