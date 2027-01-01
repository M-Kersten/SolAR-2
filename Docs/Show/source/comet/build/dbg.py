import sys, numpy as np, episode as EP, events as EV, shop as SH
SH.build("nl"); f = EP.staging("nl"); EV.setup(f); st = f.build(f.length); P = st.vecs["cam:pos"]; L = st.vecs["cam:lens"]; C = st.vecs["cam:scene"]
v = np.linalg.norm(np.diff(P, axis=0), axis=1); cut = np.diff(C[:, 1]) != 0; v[cut] = 0
bad = np.nonzero(v > .03)[0]; print("camera jumps:", [(round(i / 25, 2), round(float(v[i]), 3), int(C[i, 1])) for i in bad][:60])
for t in (204.5, 208.0): i = int(t * 25); print(t, P[i - 2:i + 3].round(3).tolist(), st.vecs["cam:rot"][i - 2:i + 3].round(3).tolist())
