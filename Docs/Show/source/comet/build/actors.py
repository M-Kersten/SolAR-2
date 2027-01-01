"""How the characters move: from a few simple wishes (stand here, look there, hand to that place) to the place of every part."""
import numpy as np
from kit import *
from rig import *
import wubbo as WB

EYES = dict(  # left eye x y w h, top slope bottom arch; the other one is its mirror unless there are eight more
    neutral=[10.4, 0, 5.8, 7.8, 20, 0, -20, 0], happy=[10.4, .5, 7, 7, 20, 0, -9.5, 11], glad=[10.4, .3, 6.6, 7.6, 20, 0, -6.5, 3.5], sad=[10.2, -1, 5.8, 7, 1.8, -.5, -20, 0], surprised=[10.8, .6, 7.2, 9.6, 20, 0, -20, 0],
    closed=[10.4, -1, 6.6, 1.1, 20, 0, -20, 0], angry=[10.2, -.6, 5.8, 7, 2.6, .5, -20, 0], sly=[10.4, -.6, 6.4, 6.2, 1.6, .12, -20, 0], small=[9.6, -.5, 4.2, 5.2, 20, 0, -20, 0],
    thinking=[8.6, 3, 5.8, 3.2, 20, 0, -20, 0, -12.4, 3.4, 5.8, 7.2, 20, 0, -20, 0], wink=[10.4, .4, 6.4, 8, 20, 0, -20, 0, -10.4, -.5, 7, 6, 20, 0, -8, 11.5], proud=[10.4, .4, 7, 6.4, 3.2, -.10, -9.5, 6])
def eyes(name):
    e = EYES[name]; return np.array(e if len(e) == 16 else e + [-e[0]] + e[1:5] + [-e[5]] + e[6:], float)
W_REST = np.array([.2423, .151, -.0447])

def wubbo(st, pos, yaw, lean, roll, head, handL, handR, palmL, palmR, curlL, curlR, eye, blink, bright, mast, sway, stretch=0, show=None, voice=None):
    """head: yaw, pitch, roll. hands: places in the world. palm: which way the back of the hand looks (in his own axes). curl: 0 open, 1 fist"""
    n = st.n; q = euler(yaw, lean, roll); at = lambda v: pos + turn(q, v); sc = np.stack([1 - stretch * .5, 1 + stretch, 1 - stretch * .5], -1) if np.ndim(stretch) else (1, 1, 1)
    ssc = np.asarray(sc) * np.ones((n, 3)); atb = lambda v: pos + turn(q, v * ssc)
    st.node("W.body", pos, q, ssc, show); st.node("W.icon", pos, q, ssc, show)
    hp = atb(WB.HEAD_PIVOT); qh = mul(q, euler(head[:, 0], head[:, 1], head[:, 2])); st.node("W.head", hp, qh, 1, show)
    st.node("W.mast", hp + turn(qh, WB.MAST_FOOT - WB.HEAD_PIVOT), mul(qh, Q((0, 0, 1), mast[:, 0]), Q((1, 0, 0), mast[:, 1])), 1, show)
    for k, (name, a) in enumerate((("W.tailA", 1), ("W.tailB", .8))): st.node(name, atb(WB.TAILS[k]), mul(q, Q((0, 1, 0), sway[:, 0] * a), Q((0, 0, 1), sway[:, 1] * a)), 1, show)
    for side, k, hand, palm, curl in (("L", np.ones(3), handL, palmL, curlL), ("R", WB.MX, handR, palmR, curlR)):
        s0 = atb(WB.SHOULDER * k); d = hand - s0; r = np.linalg.norm(d, axis=1, keepdims=True); full = WB.UPPER + WB.LOWER
        s = s0 + unit(d) * np.clip(r - full, 0, .30); back = turn(q, palm)
        elbow, hh = two_bones(s, hand, WB.UPPER, WB.LOWER, turn(q, np.array([.5 * k[0], -.7, .7])))
        qa = between(WB.ARM * k, elbow - s, WB.PALM * k, back); qf = between(WB.FORE * k, hh - elbow, WB.PALM * k, back)
        st.node("W.arm" + side, s, qa, 1, show); st.node("W.fore" + side, elbow, qf, 1, show)
        fore, pm, front = WB.FORE * k, WB.PALM * k, WB.FRONT * k
        for f in range(4):
            v = unit(fore * .5 + front) if f == 3 else fore; c = curl if curl.ndim == 1 else curl[:, f]
            st.node(f"W.f{f}{side}", elbow + turn(qf, (WB.FINGER_AT[f] - WB.ELBOW) * k), mul(qf, Q(np.cross(v, -pm), c * (62 if f == 3 else 98))), 1, show)
        p0 = atb(WB.HOSE_START * k); ax = turn(q, WB.SOCKET_AXIS * k); L = np.linalg.norm(s - p0, axis=1, keepdims=True); m = "W.hose" + side
        thin = np.clip(1.08 - L[:, 0] * 1.1, .62, 1.0)
        st.vec(m + ":_P0", np.concatenate([p0, thin[:, None]], 1)); st.vec(m + ":_P1", p0 + ax * (L * .34)); st.vec(m + ":_P2", s - unit(s - p0) * L * .33); st.vec(m + ":_P3", s)
        st.node(m, (0, 0, 0), (0, 0, 0, 1), 1, show)
    e = eye * (1 - blink[:, None]) + eyes("closed") * blink[:, None]
    # The eyes move along with where he looks, and hop with his voice
    hop = 0 if voice is None else voice * 1.0; e = e.copy(); e[:, 1] += hop; e[:, 9] += hop
    for a, k in (("_LeftEye", 0), ("_LeftLids", 4), ("_RightEye", 8), ("_RightLids", 12)): st.vec("wubbo:" + a, e[:, k:k + 4])
    st.vec("wubbo:_Look", bright, 1, 0, 0)

def wubbo_parts():
    mats = [dict(name="wubbo", shader="Film/Wubbo", props=dict(_Base="wubbo.png", _Mask="wubbo_mask.data.png", _Normal="wubbo_normal.data.png")),
            dict(name="W.icon", shader="Film/Glass", noShadow=True, glass=True, props=dict(_Color=[0, 0, 0, 0], _MapOn=0, _Edge=0))]
    objs = []
    for s in "LR": mats.append(dict(name="W.hose" + s, shader="Film/Surface", props=dict(_Color=list(lin((.115, .130, .180))) + [1], _Rough=.78, _Tube=1))); objs.append(("W.hose", "W.hose" + s, "W/W.hose" + s))
    for m in ["W.body", "W.head", "W.mast", "W.tailA", "W.tailB"] + [f"W.{p}{s}" for p in ("arm", "fore", "f0", "f1", "f2", "f3") for s in "LR"]: objs.append((m, "wubbo", "W/" + m))
    return mats, objs

import odette as OD
def odette(st, pos, yaw, lean, roll, stretch, head, gaze, lid, low, brow, mouth, nose, handL, handR, palmL, palmR, curlL, curlR, bun, collar, feet=None, mitts=None, show=None, spreadL=0, spreadR=0):
    """gaze: yaw, pitch of the eyes from the head. lid: 1 open, 0 closed. low: 1 = lower lid up (a real smile). brow: L up, R up, tilt (+ worried, - angry). mouth: width, open, round, smile. nose: pitch, wide, roll"""
    n = st.n; one = np.ones(n); q = euler(yaw, lean, roll); sc = np.stack([1 - stretch * .5, 1 + stretch, 1 - stretch * .5], -1); at = lambda v: pos + turn(q, np.asarray(v) * sc)
    for k in ("coat", "band", "buttons", "neck", "brooch"): st.node("O." + k, pos, q, sc, show)
    st.node("O.collar", at(np.array([0, .86, 0])) - turn(mul(q, euler(collar[:, 0], collar[:, 1])), np.array([0, .86, 0])), mul(q, euler(collar[:, 0], collar[:, 1])), 1, show)
    qy = euler(yaw)
    for s, k in (("L", 1), ("R", -1)): f = 0 if feet is None else feet[0 if s == "L" else 1]; st.node("O.boot" + s, pos + turn(qy, np.array([.078 * k, 0, 0]) + f), mul(qy, Q((0, 1, 0), -9 * k)), 1, show)
    P = at(OD.NECK); qh = mul(q, euler(head[:, 0], head[:, 1], head[:, 2])); H = lambda v: P + turn(qh, (np.asarray(v) - OD.NECK0) * OD.HS); hs = np.ones((n, 3)) * OD.HS
    for k in ("head", "hair"): st.node("O." + k, H(OD.HEADC), qh, hs, show)
    st.node("O.nose", H(OD.NOSE), mul(qh, euler(nose[:, 2] * 0, nose[:, 0], nose[:, 2])), np.stack([1 + nose[:, 1], 1 + nose[:, 1] * .25, one], 1) * OD.HS, show)
    qb = mul(qh, euler(0 * yaw, bun[:, 1], bun[:, 0])); base = OD.BUN - np.array([0, .055, 0]); top = H(base) + turn(qb, np.array([0, .055, 0]) * OD.HS); st.node("O.bun", top, qb, hs, show); st.node("O.pin", top, qb, hs, show)
    for s, k in (("L", 1.), ("R", -1.)):
        m = np.array([k, 1, 1]); e = H(OD.EYE * m); st.node("O.eye" + s, e, mul(qh, euler(gaze[:, 0], gaze[:, 1])), hs, show)
        li = lid if lid.ndim == 1 else lid[:, 0 if k > 0 else 1]; st.node("O.lid" + s, e, mul(qh, Q((0, 0, 1), -4 * k), Q((1, 0, 0), np.interp(li, [-.12, 0, 1, 1.35], [-23, -15, 33, 50]) + gaze[:, 1] * .55)), hs, show)
        st.node("O.lower" + s, e, mul(qh, Q((1, 0, 0), np.interp(low, [0, 1], [-39, -8]) + gaze[:, 1] * .25)), hs, show)
        b = OD.BROW * m; up = brow[:, 0 if k > 0 else 1]; st.node("O.brow" + s, H(b + np.stack([0 * up, up * .021, up * .0035], 1)), mul(qh, Q((0, 1, 0), -19 * k), Q((0, 0, 1), (-brow[:, 2] * 17 + 5) * k)), hs, show)
        ear = H(OD.EAR * m); st.node("O.ear" + s, ear, mul(qh, Q((0, 1, 0), 12 * k)), hs, show); st.node("O.pearl" + s, H((OD.EAR + np.array([.003, -.026, -.004])) * m), mul(euler(yaw + head[:, 0]), Q((0, 0, 1), bun[:, 0] * .9), Q((1, 0, 0), bun[:, 1] * .9)), hs, show)
        hand, palm, curl, spread = (handL, palmL, curlL, spreadL) if k > 0 else (handR, palmR, curlR, spreadR)
        s0 = at(OD.SHOULDER * m); back = turn(q, palm); pole = turn(q, np.array([.75 * k, -.75, .55])); elbow, g = two_bones(s0, hand, OD.UP, OD.LOW + OD.GRIP, pole); u = unit(g - elbow); wrist = elbow + u * OD.LOW; hh = np.ones((n, 3)) * OD.HAND
        name = "O.sleeve" + s; st.vec(name + ":_P0", np.concatenate([s0, one[:, None]], 1)); st.vec(name + ":_P1", s0 + (elbow - s0) * .90); st.vec(name + ":_P2", wrist + (elbow - wrist) * .90); st.vec(name + ":_P3", wrist); st.node(name, show=show if show is not None else one > 0)
        qf = between((0, -1, 0), u, (k, 0, 0), back); st.node("O.cuff" + s, wrist - u * .004, qf, 1, show); bare = np.ones(n, bool) if mitts is None else ~mitts; bare = bare if show is None else bare & show
        st.node("O.hand" + s, wrist, qf, hh, bare)
        if mitts is not None: st.node("O.mitt" + s, wrist, qf, (k, 1, 1) * hh, mitts)
        fore, pm = np.array([0, -1., 0]), np.array([k, 0, 0])
        for f in range(4):
            c = curl if curl.ndim == 1 else curl[:, f]; st.node(f"O.f{f}{s}", wrist + turn(qf, OD.FINGERS[f] * OD.HAND), mul(qf, Q(np.cross(fore, -pm), c * 95 + 6), Q((1, 0, 0), (f - 1.5) * -(3 + 7 * np.asarray(spread) * one) * (1 - np.clip(c, 0, 1)))), hh, bare)
        c = curl if curl.ndim == 1 else curl[:, 4]; t0 = Q((1, 0, 0), 48 - c * 14); v = turn(Q((1, 0, 0), 40), fore); st.node("O.th" + s, wrist + turn(qf, OD.THUMB * OD.HAND), mul(qf, Q(np.cross(v, -pm), c * 46 + 4), t0), hh, bare)
    st.vec("O.head:_Mouth", mouth)

def odette_parts():
    c = lambda h, a=1: list(lin(h)) + [a]; M = []; S = lambda name, **k: M.append(dict(name=name, shader="Film/Surface", props=k))
    M.append(dict(name="O.head", shader="Film/Head", props=dict(_Color=c(OD.SKIN), _Blush=c("#d8694f", .42), _Lips=c("#b3202e"), _Place=[0, -.0795, 0, 1], _Tongue=[0, 0, 1, 0], _Shadow=c("#8a5a8f", .55), _EyeL=[.0520, .036, .046, 0], _Cheeks=[.078, -.034, .038, 0], _Rough=.46)))
    M.append(dict(name="O.eye", shader="Film/Eye", props=dict(_Iris=c("#3f7d63")[:3] + [.46], _Pupil=.22)))
    S("O.flesh", _Color=c(OD.SKIN), _Rough=.44, _Skin=.8); S("O.lid", _Color=c("#a5668f"), _Rough=.38, _Skin=.4, _Sheen=.2); S("O.lower", _Color=c("#c98a78"), _Rough=.45, _Skin=.7)
    S("O.hair", _Color=c(OD.HAIR), _Rough=.36, _Sheen=.35, _Skin=.15); S("O.brow", _Color=c("#8d8396"), _Rough=.6); S("O.gold", _Color=[1, 1, 1, 1], _Rough=.24, _Metal=1); S("O.pearl", _Color=c("#fdf3e6"), _Rough=.18, _Spec=1.6, _Skin=.3)
    S("O.coat", _Color=c(OD.PLUM), _Color2=c("#4c1739", .7), _Kind=2, _Scale=[190, 190, 190, 1], _Bump=.55, _Rough=.86, _Sheen=.55); S("O.band", _Color=c("#421330"), _Rough=.40, _Sheen=.5)
    S("O.collar", _Color=c("#fbf0dc"), _Color2=c("#cdb797", .6), _Kind=2, _Scale=[85, 85, 85, 1], _Bump=1.0, _Rough=.95, _Sheen=.7); S("O.brooch", _Color=c("#17a6a0"), _Rough=.12, _Spec=1.8, _Skin=.2)
    S("O.boot", _Color=c("#2b0f24"), _Rough=.22); S("O.glove", _Color=c("#f7ecd6"), _Color2=c("#e3d2b4", .5), _Kind=5, _Scale=[420, 420, 420, 1], _Bump=.12, _Rough=.5, _Sheen=.15, _Skin=.2)
    for s in "LR": S("O.sleeve" + s, _Color=c(OD.PLUM), _Color2=c("#4c1739", .7), _Kind=2, _Scale=[190, 190, 66, 1], _Bump=.55, _Rough=.86, _Sheen=.55, _Tube=1)
    o = [("O.head", "O.head", "O/O.head"), ("O.hair", "O.hair", "O/O.hair"), ("O.bun", "O.hair", "O/O.bun"), ("O.pin", "O.gold", "O/O.pin"), ("O.nose", "O.flesh", "O/O.nose"), ("O.neck", "O.flesh", "O/O.neck"), ("O.coat", "O.coat", "O/O.coat"), ("O.band", "O.band", "O/O.band"), ("O.buttons", "O.gold", "O/O.buttons"), ("O.collar", "O.collar", "O/O.collar"), ("O.brooch", "O.brooch", "O/O.brooch")]
    for s in "LR":
        o += [("O.eye", "O.eye", "O/O.eye" + s), ("O.lid" + s, "O.lid", "O/O.lid" + s), ("O.lower", "O.lower", "O/O.lower" + s), ("O.brow" + s, "O.brow", "O/O.brow" + s), ("O.ear" + s, "O.flesh", "O/O.ear" + s), ("O.pearl", "O.pearl", "O/O.pearl" + s), ("O.boot", "O.boot", "O/O.boot" + s), ("O.sleeve", "O.sleeve" + s, "O/O.sleeve" + s), ("O.cuff", "O.collar", "O/O.cuff" + s), ("O.hand" + s, "O.glove", "O/O.hand" + s), ("O.thumb", "O.glove", "O/O.th" + s)] + [("O.finger", "O.glove", f"O/O.f{f}{s}") for f in range(4)]
    return M, o
