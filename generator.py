# generator.py - makes JEE-style practice questions automatically.
# Numbers are random but the answer is always COMPUTED by the code, so it is correct by construction.
# A fixed random seed per chapter means the same questions are made every time the site starts.
import math, random
from fractions import Fraction as F

R = random.Random(2026)
TEMPLATES, FACTS = {}, {}
pick = lambda x: R.choice(x)


def T(ch):
    """Decorator: registers a question template for a chapter."""
    def deco(fn):
        TEMPLATES.setdefault(ch, []).append(lambda: fn(ch))
        return fn
    return deco


def N(v, unit=""):
    """Formats a number nicely (5, 0.25, 1/3) and adds a unit."""
    if not isinstance(v, str):
        v = F(v).limit_denominator(100000)
        d = v.denominator
        while d % 2 == 0: d //= 2
        while d % 5 == 0: d //= 5
        if v.denominator == 1: v = str(v.numerator)
        elif d == 1: v = ("%.6f" % float(v)).rstrip("0").rstrip(".")
        else: v = "%d/%d" % (v.numerator, v.denominator)
    return (v + " " + unit).strip()


def near(v):
    v = F(v)
    c = [v*2, v/2, v*4, v/4, v+1, v-1, v*3, v/3, v*10, v/10, v+2, v*F(3, 2), v*F(2, 3)]
    return [x for x in c if x != v and (x > 0 or v <= 0)]


def S(c, text, right, wrongs, lvl, sol):
    """Builds one question: the right answer plus 3 random wrong options, shuffled."""
    right = str(right)
    ws = [w for w in dict.fromkeys(map(str, wrongs)) if w != right]
    if len(ws) < 3: return None
    o = [right] + R.sample(ws, 3); R.shuffle(o)
    return (c, text, o[0], o[1], o[2], o[3], "ABCD"[o.index(right)], lvl, sol)


def Q(c, text, v, unit, lvl, sol, wrongs=None):
    right = N(v, unit)
    ws = [w for w in dict.fromkeys(N(w, unit) for w in (near(v) if wrongs is None else wrongs)) if w != right]
    for key in (lambda s: "/" in s, lambda s: "." in s):      # wrong options should look like the right one
        same = [w for w in ws if key(w) == key(right)]
        if len(same) >= 3: ws = same
    return S(c, text, right, ws, lvl, sol)


def all_questions():
    out = []
    for c in sorted(set(TEMPLATES) | set(FACTS)):
        R.seed(c); qs = []
        for s in FACTS.get(c, []):
            q, right, w1, w2, w3, sol = s.split("|")
            qs.append(S(c, q, right, [w1, w2, w3], "easy", sol))
        for _ in range(400):
            if len(qs) >= 30 or c not in TEMPLATES: break
            x = pick(TEMPLATES[c])()
            if x and x[1] not in {y[1] for y in qs if y}: qs.append(x)
        out += [x for x in qs if x]
    return out

# ============================== PHYSICS ==============================
@T("Rotational Motion")
def _(c):
    r, f = pick([F(1, 2), 1, 2, F(1, 4)]), pick([10, 20, 40, 50])
    return Q(c, f"A force of {f} N acts perpendicular to a lever arm of {N(r)} m. The torque is", F(r)*f, "N m", "easy", f"Torque = r x F = {N(r)} x {f} = {N(F(r)*f)} N m.")
@T("Rotational Motion")
def _(c):
    shape, k = pick([("uniform disc", F(1, 2)), ("thin ring", 1), ("solid sphere", F(2, 5))])
    M, r = pick([2, 4, 5, 10]), pick([1, 2, F(1, 2)])
    I = k*M*F(r)**2
    return Q(c, f"The moment of inertia of a {shape} of mass {M} kg and radius {N(r)} m about its central axis (for the sphere, a diameter) is", I, "kg m^2", "medium", f"I = k M R^2 with k = {N(k)}, so I = {N(I)} kg m^2.")
@T("Rotational Motion")
def _(c):
    I, w = pick([2, 4, 5, F(1, 2)]), pick([2, 4, 10, 20])
    return Q(c, f"A body of moment of inertia {N(I)} kg m^2 rotates at {w} rad/s. Its rotational kinetic energy is", F(I)*w*w/2, "J", "easy", f"KE = (1/2) I w^2 = {N(F(I)*w*w/2)} J.")
@T("Rotational Motion")
def _(c):
    I1, w1, I2 = pick([4, 6, 8]), pick([2, 3, 5]), pick([1, 2])
    return Q(c, f"A skater with moment of inertia {I1} kg m^2 spins at {w1} rad/s. She pulls her arms in and her moment of inertia becomes {I2} kg m^2. Her new angular speed is", F(I1*w1, I2), "rad/s", "medium", f"Angular momentum is conserved: {I1} x {w1} = {I2} x w, so w = {N(F(I1*w1, I2))} rad/s.")
@T("Rotational Motion")
def _(c):
    t, I = pick([20, 30, 40, 60]), pick([2, 4, 5, 10])
    return Q(c, f"A torque of {t} N m acts on a body of moment of inertia {I} kg m^2. Its angular acceleration is", F(t, I), "rad/s^2", "easy", f"alpha = torque / I = {t}/{I} = {N(F(t, I))} rad/s^2.")

@T("Gravitation")
def _(c):
    k = pick([2, 3, 4, 5])
    return Q(c, f"At a height of {k-1}R above Earth's surface (R = Earth's radius), the acceleration due to gravity is g/n. The value of n is", k*k, "", "medium", f"g' = g R^2/(R+h)^2 = g/{k}^2, so n = {k*k}.")
@T("Gravitation")
def _(c):
    m, r = pick([2, 4, 8, 9]), pick([2, 3])
    return Q(c, f"A planet has {m} times the mass of Earth and {r} times its radius. Its surface gravity, in units of Earth's g, is", F(m, r*r), "g", "medium", f"g is proportional to M/R^2, so g_planet = {m}/{r*r} g.")
@T("Gravitation")
def _(c):
    k = pick([4, 9, 16, 25]); t = math.isqrt(k)**3
    return Q(c, f"A satellite's orbital radius becomes {k} times larger. By Kepler's third law its time period becomes how many times larger?", t, "times", "medium", f"T^2 is proportional to r^3, so T is proportional to r^1.5 = {t}.")
@T("Gravitation")
def _(c):
    m, r = pick([(4, 1), (9, 1), (16, 1), (9, 4), (16, 4)])
    v = F(math.isqrt(m), math.isqrt(r))
    return Q(c, f"A planet has {m} times Earth's mass and {r} times Earth's radius. Its escape speed compared with Earth's is", v, "times", "medium", f"v_escape is proportional to sqrt(M/R) = sqrt({m}/{r}) = {N(v)}.")

@T("Properties of Solids and Liquids")
def _(c):
    h = pick([2, 5, 10, 20, 30, 50])
    return Q(c, f"The gauge pressure at a depth of {h} m in water (density 1000 kg/m^3, g = 10 m/s^2) is", 10*h, "kPa", "easy", f"P = rho g h = 1000 x 10 x {h} = {10000*h} Pa = {10*h} kPa.")
@T("Properties of Solids and Liquids")
def _(c):
    f, a = pick([100, 200, 500, 1000]), pick([F(1, 100), F(1, 50), F(1, 20)])
    return Q(c, f"A force of {f} N acts normally on an area of {N(a)} m^2. The stress is", f/a, "Pa", "easy", f"Stress = F/A = {f}/{N(a)} = {N(f/a)} Pa.")
@T("Properties of Solids and Liquids")
def _(c):
    v = pick([2, 3, 5, 8, 10, 20])
    return Q(c, f"A body of volume {v} litres is completely immersed in water (1000 kg/m^3, g = 10 m/s^2). The buoyant force is", 10*v, "N", "easy", f"F = rho V g = 1000 x {v}x10^-3 x 10 = {10*v} N.")
@T("Properties of Solids and Liquids")
def _(c):
    k = pick([2, 3, 4, 5])
    return Q(c, f"The radius of a capillary tube is reduced to 1/{k} of its value. The rise of liquid in it becomes how many times?", k, "times", "easy", "h = 2T cos(theta)/(r rho g), so h is inversely proportional to r.")
@T("Properties of Solids and Liquids")
def _(c):
    a, f = pick([10, 20, 50, 100]), pick([10, 20, 40])
    return Q(c, f"In a hydraulic lift the large piston has {a} times the area of the small piston. A force of {f} N acts on the small piston. The force on the large piston is", a*f, "N", "easy", "Pressure is the same on both pistons, so F2 = F1 x (A2/A1).")

@T("Thermodynamics")
def _(c):
    q, w = pick([500, 800, 1000, 1200]), pick([100, 200, 300, 400])
    return Q(c, f"A gas absorbs {q} J of heat and does {w} J of work. The change in its internal energy is", q-w, "J", "easy", f"Delta U = Q - W = {q} - {w} = {q-w} J.")
@T("Thermodynamics")
def _(c):
    p1, v1, v2 = pick([2, 4, 6]), pick([6, 8, 12]), pick([2, 3, 4])
    return Q(c, f"An ideal gas at {p1} atm and {v1} L is compressed isothermally to {v2} L. The final pressure is", F(p1*v1, v2), "atm", "medium", f"Boyle's law: P1V1 = P2V2, so P2 = {p1} x {v1}/{v2} = {N(F(p1*v1, v2))} atm.")
@T("Thermodynamics")
def _(c):
    t1, t2 = pick([(500, 300), (400, 300), (600, 300), (800, 400), (1000, 600), (500, 400)])
    e = (1 - F(t2, t1))*100
    return Q(c, f"A Carnot engine works between {t1} K and {t2} K. Its efficiency is", e, "%", "medium", f"Efficiency = 1 - T2/T1 = 1 - {t2}/{t1} = {N(e)}%.")
@T("Thermodynamics")
def _(c):
    m, dt = pick([F(1, 2), 1, 2, 3]), pick([5, 10, 20])
    return Q(c, f"The heat needed to raise the temperature of {N(m)} kg of water by {dt} K (specific heat 4200 J/kg K) is", 4200*F(m)*dt, "J", "easy", f"Q = m c dT = {N(m)} x 4200 x {dt} = {N(4200*F(m)*dt)} J.")
@T("Thermodynamics")
def _(c):
    w = pick([100, 200, 300, 500])
    return Q(c, f"In an adiabatic expansion a gas does {w} J of work. The change in its internal energy is", -w, "J", "medium", "Q = 0, so Delta U = -W.", wrongs=[w, 0, 2*w, -2*w])
@T("Thermodynamics")
def _(c):
    p, dv = pick([100, 200, 50]), pick([2, 3, 5])
    return Q(c, f"A gas expands by {dv} L at a constant pressure of {p} kPa. The work done by the gas is", p*dv, "J", "easy", f"W = P dV = {p} kPa x {dv} L = {p*dv} J.")

@T("Kinetic Theory of Gases")
def _(c):
    k = pick([2, 3, 4])
    return Q(c, f"The temperature of a gas is raised from 300 K to {300*k*k} K. Its rms speed becomes how many times?", k, "times", "easy", "v_rms is proportional to sqrt(T).")
@T("Kinetic Theory of Gases")
def _(c):
    r = pick([2, 3, 4, 5])
    return Q(c, f"The absolute temperature of a gas is made {r} times. Its average translational kinetic energy becomes how many times?", r, "times", "easy", "Average KE = (3/2) k T, proportional to T.")
@T("Kinetic Theory of Gases")
def _(c):
    n, t, p = pick([1, 2, 3]), pick([300, 400]), pick([1, 2, 4])
    v = F("0.082")*n*t/p
    return Q(c, f"The volume of {n} mol of an ideal gas at {t} K and {p} atm (R = 0.082 L atm/(mol K)) is", v, "L", "medium", f"V = nRT/P = {n} x 0.082 x {t}/{p} = {N(v)} L.")
@T("Kinetic Theory of Gases")
def _(c):
    g, v = pick([("monoatomic", "3R/2"), ("rigid diatomic", "5R/2"), ("non-linear polyatomic (rigid)", "3R")])
    return S(c, f"The molar heat capacity at constant volume (Cv) of a {g} ideal gas is", v, ["3R/2", "5R/2", "7R/2", "R/2", "3R", "R"], "medium", "Cv = (f/2) R, where f is the number of degrees of freedom: 3, 5 and 6.")
@T("Kinetic Theory of Gases")
def _(c):
    a, b, ma, mb, r = pick([("H2", "O2", 2, 32, 4), ("CH4", "SO2", 16, 64, 2), ("He", "SO2", 4, 64, 4)])
    return Q(c, f"At the same temperature, the ratio of the rms speed of {a} to that of {b} (molar masses {ma} and {mb}) is", r, "", "medium", f"v_rms is proportional to 1/sqrt(M): sqrt({mb}/{ma}) = {r}.")

@T("Oscillations and Waves")
def _(c):
    n = pick([2, 3, 4])
    return Q(c, f"The mass attached to a spring is made {n*n} times. The time period becomes how many times?", n, "times", "easy", "T = 2 pi sqrt(m/k), so T is proportional to sqrt(m).")
@T("Oscillations and Waves")
def _(c):
    t = pick(["0.02", "0.01", "0.05", "0.25", "0.5", "0.1", "0.04"])
    return Q(c, f"The time period of an oscillation is {t} s. Its frequency is", 1/F(t), "Hz", "easy", f"f = 1/T = 1/{t} = {N(1/F(t))} Hz.")
@T("Oscillations and Waves")
def _(c):
    f, l = pick([50, 100, 200, 500]), pick(["0.5", "2", "3", "0.2", "4"])
    return Q(c, f"A wave has frequency {f} Hz and wavelength {l} m. Its speed is", f*F(l), "m/s", "easy", f"v = f x wavelength = {f} x {l} = {N(f*F(l))} m/s.")
@T("Oscillations and Waves")
def _(c):
    a, w, m = pick(["0.1", "0.2", "0.05"]), pick([10, 20, 50]), pick([1, 2])
    v = F(a)*w if m == 1 else F(a)*w*w
    return Q(c, f"A particle in SHM has amplitude {a} m and angular frequency {w} rad/s. Its maximum {'speed' if m == 1 else 'acceleration'} is", v, "m/s" if m == 1 else "m/s^2", "medium", "v_max = A w and a_max = A w^2.")
@T("Oscillations and Waves")
def _(c):
    n = pick([2, 3, 4])
    return Q(c, f"The length of a simple pendulum is made {n*n} times. Its time period becomes how many times?", n, "times", "easy", "T = 2 pi sqrt(L/g), so T is proportional to sqrt(L).")
@T("Oscillations and Waves")
def _(c):
    f1, d = pick([256, 300, 400, 512]), pick([2, 4, 5, 8])
    return Q(c, f"Two tuning forks of frequencies {f1} Hz and {f1+d} Hz are sounded together. The number of beats per second is", d, "", "easy", "Beat frequency = difference of the two frequencies.")

@T("Electrostatics")
def _(c):
    k = pick([2, 3, 4, 5])
    return Q(c, f"The distance between two point charges is made {k} times. The force between them becomes how many times?", F(1, k*k), "times", "easy", "Coulomb's law: F is proportional to 1/r^2.")
@T("Electrostatics")
def _(c):
    a, b = pick([2, 3, 4]), pick([2, 3, 4])
    return Q(c, f"One of two point charges is made {a} times and the other {b} times (same distance). The force becomes how many times?", a*b, "times", "easy", "F is proportional to q1 x q2.")
@T("Electrostatics")
def _(c):
    e, q = pick([3, 5, 10, 20]), pick([2, 3, 4, 5])
    return Q(c, f"A charge of {q} C experiences a force of {e*q} N in a uniform electric field. The field is", e, "N/C", "easy", f"E = F/q = {e*q}/{q} = {e} N/C.")
@T("Electrostatics")
def _(c):
    C, m = pick([2, 4, 6, 10]), pick(["series", "parallel"])
    v = F(C, 2) if m == "series" else 2*C
    return Q(c, f"Two identical capacitors of {C} microfarad each are connected in {m}. The equivalent capacitance is", v, "microfarad", "easy", "Series: C/2. Parallel: 2C.")
@T("Electrostatics")
def _(c):
    C, V = pick([2, 4, 10]), pick([10, 20, 50])
    return Q(c, f"The energy stored in a {C} microfarad capacitor charged to {V} V is", F(C*V*V, 2), "microjoule", "medium", f"U = (1/2) C V^2 = (1/2)({C})({V})^2 = {N(F(C*V*V, 2))} microjoule.")
@T("Electrostatics")
def _(c):
    v, q = pick([5, 10, 20]), pick([2, 4, 5])
    return Q(c, f"{v*q} J of work is done in moving a charge of {q} C between two points. The potential difference is", v, "V", "easy", "V = W/q.")

@T("Current Electricity")
def _(c):
    I, R_ = pick([2, 3, 5]), pick([4, 6, 10])
    if pick([0, 1]): return Q(c, f"A current of {I} A flows through a {R_} ohm resistor. The potential difference across it is", I*R_, "V", "easy", "V = I R.")
    return Q(c, f"A potential difference of {I*R_} V is applied across a {R_} ohm resistor. The current is", I, "A", "easy", "I = V/R.")
@T("Current Electricity")
def _(c):
    a, b = pick([(6, 3), (12, 4), (20, 5), (30, 6), (10, 10), (15, 10), (12, 6)])
    return Q(c, f"Two resistors of {a} ohm and {b} ohm are connected in parallel. The equivalent resistance is", F(a*b, a+b), "ohm", "easy", f"R = ab/(a+b) = {a*b}/{a+b} = {N(F(a*b, a+b))} ohm.")
@T("Current Electricity")
def _(c):
    v, r = pick([(10, 5), (20, 10), (20, 20), (100, 50), (20, 40), (10, 20)])
    return Q(c, f"A {r} ohm resistor is connected across {v} V. The power dissipated is", F(v*v, r), "W", "easy", f"P = V^2/R = {v*v}/{r} = {N(F(v*v, r))} W.")
@T("Current Electricity")
def _(c):
    rs = [pick([1, 2, 3, 4, 5, 6, 8, 10]) for _ in range(3)]
    return Q(c, f"Three resistors of {rs[0]} ohm, {rs[1]} ohm and {rs[2]} ohm are connected in series. The equivalent resistance is", sum(rs), "ohm", "easy", "In series, resistances add.")
@T("Current Electricity")
def _(c):
    k = pick([2, 3])
    return Q(c, f"The radius of a wire is made {k} times (same length and material). Its resistance becomes how many times?", F(1, k*k), "times", "medium", "R = rho L/(pi r^2), so R is proportional to 1/r^2.")
@T("Current Electricity")
def _(c):
    i, r, t = pick([2, 3, 5]), pick([2, 5, 10]), pick([10, 20, 60])
    return Q(c, f"A current of {i} A flows through a {r} ohm resistor for {t} s. The heat produced is", i*i*r*t, "J", "easy", f"H = I^2 R t = {i*i} x {r} x {t} = {i*i*r*t} J.")
@T("Current Electricity")
def _(c):
    i, r, rr = pick([1, 2, 3]), pick([1, 2]), pick([3, 4, 5])
    return Q(c, f"A cell of emf {i*(rr+r)} V and internal resistance {r} ohm is connected to a {rr} ohm resistor. The current is", i, "A", "medium", f"I = E/(R + r) = {i*(rr+r)}/{rr+r} = {i} A.")

@T("Magnetic Effects of Current and Magnetism")
def _(c):
    b, i, l = pick(["0.5", "1", "2"]), pick([2, 4, 5]), pick(["0.2", "0.5", "1", "2"])
    return Q(c, f"A {l} m wire carrying {i} A is perpendicular to a magnetic field of {b} T. The force on it is", F(b)*i*F(l), "N", "easy", "F = B I L.")
@T("Magnetic Effects of Current and Magnetism")
def _(c):
    i, r = pick([5, 10, 20, 25]), pick(["0.1", "0.2", "0.5"])
    return Q(c, f"The magnetic field at a distance of {r} m from a long straight wire carrying {i} A is (mu0/4pi = 10^-7 SI)", F(2, 10)*i/F(r), "x 10^-6 T", "medium", "B = mu0 I/(2 pi r) = 2 x 10^-7 x I/r.")
@T("Magnetic Effects of Current and Magnetism")
def _(c):
    q, v, b = pick([2, 4, 5]), pick([10, 20, 100]), pick(["0.5", "1", "2"])
    return Q(c, f"A charge of {q} microcoulomb moves at {v} m/s perpendicular to a field of {b} T. The force on it is", q*v*F(b), "microN", "easy", "F = q v B.")
@T("Magnetic Effects of Current and Magnetism")
def _(c):
    a, b = pick([2, 3, 4]), pick([2, 3, 4])
    return Q(c, f"In a solenoid the current is made {a} times and the number of turns per unit length {b} times. The magnetic field becomes how many times?", a*b, "times", "easy", "B = mu0 n I.")
@T("Magnetic Effects of Current and Magnetism")
def _(c):
    k = pick([2, 3, 4])
    return Q(c, f"A charged particle moves in a circle in a magnetic field. Its kinetic energy is made {k*k} times. The radius becomes how many times?", k, "times", "medium", "r = m v/(q B) and v is proportional to sqrt(KE).")

@T("Electromagnetic Induction and Alternating Currents")
def _(c):
    n, dp, dt = pick([50, 100, 200]), pick(["0.02", "0.05", "0.1"]), pick(["0.1", "0.2", "0.5"])
    return Q(c, f"A coil of {n} turns has its flux changed by {dp} Wb in {dt} s. The induced emf is", n*F(dp)/F(dt), "V", "easy", "emf = N x (change in flux)/time.")
@T("Electromagnetic Induction and Alternating Currents")
def _(c):
    k = pick([100, 110, 220, 50])
    return Q(c, f"The peak value of an AC voltage is {k}*sqrt(2) V. Its rms value is", k, "V", "easy", "V_rms = V_peak/sqrt(2).")
@T("Electromagnetic Induction and Alternating Currents")
def _(c):
    vp, np_, ns = pick([20, 50, 100, 220]), pick([100, 200]), pick([50, 500, 1000, 2000])
    return Q(c, f"A transformer has {np_} primary turns and {ns} secondary turns. The primary voltage is {vp} V. The secondary voltage is", F(vp*ns, np_), "V", "medium", "Vs/Vp = Ns/Np.")
@T("Electromagnetic Induction and Alternating Currents")
def _(c):
    w, l = pick([50, 100, 200]), pick(["0.2", "0.1", "0.5"])
    return Q(c, f"An inductor of {l} H is used in an AC circuit with angular frequency {w} rad/s. Its reactance is", w*F(l), "ohm", "easy", "X_L = w L.")
@T("Electromagnetic Induction and Alternating Currents")
def _(c):
    w, cc = pick([100, 200, 1000]), pick([10, 50, 100])
    return Q(c, f"A {cc} microfarad capacitor is used in an AC circuit with angular frequency {w} rad/s. Its reactance is", F(10**6, w*cc), "ohm", "medium", "X_C = 1/(w C), with C in farads.")
@T("Electromagnetic Induction and Alternating Currents")
def _(c):
    l, i = pick(["0.5", "1", "2", "4"]), pick([2, 4, 5])
    return Q(c, f"The energy stored in an inductor of {l} H carrying {i} A is", F(l)*i*i/2, "J", "easy", "U = (1/2) L I^2.")
@T("Electromagnetic Induction and Alternating Currents")
def _(c):
    r, x = pick([(3, 4), (6, 8), (5, 12), (8, 6)]); z = math.isqrt(r*r + x*x)
    return Q(c, f"In a series LR circuit R = {r} ohm and X_L = {x} ohm. The power factor is", F(r, z), "", "medium", f"Z = sqrt({r}^2 + {x}^2) = {z}, and cos(phi) = R/Z = {N(F(r, z))}.")

@T("Electromagnetic Waves")
def _(c):
    l = pick([1, 3, 10, 30, 100, F(3, 10)])
    return Q(c, f"The wavelength of an electromagnetic wave in vacuum is {N(l)} m (c = 3 x 10^8 m/s). Its frequency is", 300/F(l), "MHz", "easy", "f = c/wavelength.")
@T("Electromagnetic Waves")
def _(c):
    f = pick([100, 300, 30, 3, 1000, 600])
    return Q(c, f"An electromagnetic wave in vacuum has frequency {f} MHz (c = 3 x 10^8 m/s). Its wavelength is", 300/F(f), "m", "easy", "wavelength = c/f.")
@T("Electromagnetic Waves")
def _(c):
    t = pick([2, 5, 10, 20, 50])
    return Q(c, f"Light travels for {t} s in vacuum. The distance covered is", 3*t, "x 10^8 m", "easy", "d = c t, with c = 3 x 10^8 m/s.")
FACTS["Electromagnetic Waves"] = [
    "Which electromagnetic radiation has the highest frequency?|Gamma rays|Radio waves|Infrared|Microwaves|Gamma rays have the shortest wavelength and highest frequency.",
    "Electromagnetic waves used in TV remote controls are|Infrared|Ultraviolet|X-rays|Gamma rays|Remote controls use infrared radiation.",
    "Which of these is NOT an electromagnetic wave?|Sound waves|Light|Radio waves|X-rays|Sound is a mechanical wave.",
    "In an electromagnetic wave the electric and magnetic fields are|Perpendicular to each other and to the direction of travel|Parallel to each other|Parallel to the direction of travel|Out of phase by 90 degrees|E, B and the direction of travel are mutually perpendicular.",
    "Which radiation is used to kill germs in water purifiers?|Ultraviolet|Infrared|Radio waves|Microwaves|UV light damages microbial DNA.",
    "The speed of electromagnetic waves in vacuum is|3 x 10^8 m/s|3 x 10^6 m/s|3 x 10^10 m/s|Depends on frequency|All EM waves travel at c in vacuum."]

@T("Optics")
def _(c):
    f, d = pick([(10, 20), (10, 15), (20, 30), (15, 30), (10, 30), (20, 40), (12, 18)])
    return Q(c, f"An object is placed {d} cm in front of a convex lens of focal length {f} cm. The image forms at a distance of", F(f*d, d-f), "cm", "medium", f"1/v = 1/f - 1/d gives v = {f*d}/{d-f} = {N(F(f*d, d-f))} cm.")
@T("Optics")
def _(c):
    f, d = pick([(10, 30), (10, 20), (15, 30), (20, 60), (12, 24), (20, 30)])
    return Q(c, f"An object is {d} cm in front of a concave mirror of focal length {f} cm. The image forms in front of the mirror at a distance of", F(f*d, d-f), "cm", "medium", f"1/v + 1/u = 1/f gives v = {f*d}/{d-f} = {N(F(f*d, d-f))} cm.")
@T("Optics")
def _(c):
    v = pick(["2", "1.5", "1", "2.25"])
    return Q(c, f"Light travels at {v} x 10^8 m/s in a medium (c = 3 x 10^8 m/s). The refractive index of the medium is", 3/F(v), "", "easy", "n = c/v.")
@T("Optics")
def _(c):
    n, a = pick([("2", 30), ("sqrt(2)", 45), ("2/sqrt(3)", 60)])
    return S(c, f"The refractive index of a medium is {n}. The critical angle for total internal reflection is", f"{a} degrees", [f"{x} degrees" for x in (30, 45, 60, 90, 37, 53)], "medium", "sin C = 1/n.")
@T("Optics")
def _(c):
    f = pick([25, 50, 20, 10, 100, 40])
    return Q(c, f"The power of a lens of focal length {f} cm is", F(100, f), "D", "easy", "P = 1/f with f in metres.")
@T("Optics")
def _(c):
    l, D, d = pick([500, 600, 400, 700]), pick([1, 2]), pick(["1", "2", "0.5"])
    return Q(c, f"In Young's double slit experiment the wavelength is {l} nm, the slit separation is {d} mm and the screen is {D} m away. The fringe width is", F(l*D)/F(d)/1000, "mm", "medium", "beta = lambda D/d.")

@T("Dual Nature of Matter and Radiation")
def _(c):
    l = pick([620, 310, 248, 496, 124])
    return Q(c, f"The energy of a photon of wavelength {l} nm is (hc = 1240 eV nm)", F(1240, l), "eV", "easy", "E = 1240/wavelength(nm) eV.")
@T("Dual Nature of Matter and Radiation")
def _(c):
    e, p = pick([4, 5, 6, 8]), pick(["1.5", "2", "2.5", "3"])
    return Q(c, f"Light of photon energy {e} eV falls on a metal of work function {p} eV. The maximum kinetic energy of the photoelectrons is", e-F(p), "eV", "easy", "KE_max = E - work function.")
@T("Dual Nature of Matter and Radiation")
def _(c):
    k = pick([2, 3, 4, 5])
    if pick([0, 1]): return Q(c, f"The momentum of a particle is made {k} times. Its de Broglie wavelength becomes how many times?", F(1, k), "times", "easy", "wavelength = h/p.")
    return Q(c, f"The kinetic energy of a particle is made {k*k} times. Its de Broglie wavelength becomes how many times?", F(1, k), "times", "medium", "wavelength is proportional to 1/sqrt(KE).")
@T("Dual Nature of Matter and Radiation")
def _(c):
    p = pick(["2", "2.5", "4", "5"])
    return Q(c, f"The work function of a metal is {p} eV. Its threshold wavelength is (hc = 1240 eV nm)", 1240/F(p), "nm", "medium", "lambda0 = 1240/work function.")
@T("Dual Nature of Matter and Radiation")
def _(c):
    k = pick([2, 3, 4])
    return Q(c, f"The wavelength of a photon is made 1/{k} of its value. Its momentum becomes how many times?", k, "times", "easy", "p = h/wavelength.")
@T("Dual Nature of Matter and Radiation")
def _(c):
    x = pick(["1.5", "2", "3", "4.5"])
    return Q(c, f"Photoelectrons have a maximum kinetic energy of {x} eV. The stopping potential is", x, "V", "easy", "e V_stop = KE_max.")

@T("Atoms and Nuclei")
def _(c):
    t, n = pick([5, 10, 20, 30]), pick([2, 3, 4])
    return Q(c, f"A radioactive sample has half-life {t} days. The fraction left after {t*n} days is", F(1, 2**n), "", "easy", f"{n} half-lives pass, so the fraction is (1/2)^{n}.")
@T("Atoms and Nuclei")
def _(c):
    cube = {1: 1, 8: 2, 27: 3, 64: 4, 125: 5}
    a1, a2 = R.sample(list(cube), 2)
    return Q(c, f"Two nuclei have mass numbers {a1} and {a2}. The ratio of their nuclear radii (first : second) is", F(cube[a1], cube[a2]), "", "medium", "R is proportional to A^(1/3).")
@T("Atoms and Nuclei")
def _(c):
    d2 = lambda x: ("%.2f" % x).rstrip("0").rstrip(".")
    n = pick([1, 2, 3, 4, 5])
    return S(c, f"The energy of the electron in the n = {n} orbit of hydrogen is", d2(-13.6/n**2) + " eV", [d2(-13.6/k**2) + " eV" for k in (1, 2, 3, 4, 5, 6)], "easy", "E_n = -13.6/n^2 eV.")
@T("Atoms and Nuclei")
def _(c):
    a, z = pick([(14, 6), (16, 8), (23, 11), (27, 13), (35, 17), (56, 26), (238, 92), (40, 20)])
    return Q(c, f"A nucleus has mass number {a} and atomic number {z}. The number of neutrons is", a-z, "", "easy", "Neutrons = A - Z.")
@T("Atoms and Nuclei")
def _(c):
    a, z = pick([(238, 92), (226, 88), (222, 86), (214, 84), (210, 82)])
    if pick([0, 1]):
        return S(c, f"A nucleus with mass number {a} and atomic number {z} emits an alpha particle. The daughter nucleus has (A, Z) =", f"({a-4}, {z-2})", [f"({a-2}, {z-4})", f"({a-4}, {z-1})", f"({a}, {z-2})", f"({a-4}, {z+2})"], "medium", "An alpha particle carries away 4 nucleons and 2 protons.")
    return S(c, f"A nucleus with mass number {a} and atomic number {z} emits a beta-minus particle. The daughter nucleus has (A, Z) =", f"({a}, {z+1})", [f"({a}, {z-1})", f"({a-4}, {z-2})", f"({a+1}, {z})", f"({a-1}, {z+1})"], "medium", "A neutron turns into a proton, so Z rises by 1 and A is unchanged.")
@T("Atoms and Nuclei")
def _(c):
    dm = pick(["0.01", "0.02", "0.03", "0.05"])
    return Q(c, f"The mass defect of a nucleus is {dm} u (1 u = 931.5 MeV). Its binding energy is", F(dm)*F("931.5"), "MeV", "medium", "Binding energy = mass defect x 931.5 MeV.")

GATES = {"AND": "0, 0, 0, 1", "OR": "0, 1, 1, 1", "NAND": "1, 1, 1, 0", "NOR": "1, 0, 0, 0", "XOR": "0, 1, 1, 0", "XNOR": "1, 0, 0, 1"}
for _g, _s in GATES.items():
    TEMPLATES.setdefault("Electronic Devices", []).append(
        lambda g=_g, s=_s: S("Electronic Devices", f"A logic gate gives outputs {s} for inputs 00, 01, 10 and 11 respectively. The gate is", g, list(GATES), "medium", f"This is the truth table of the {g} gate."))
FACTS["Electronic Devices"] = [
    "In forward bias the depletion layer of a p-n junction|Becomes narrower|Becomes wider|Disappears permanently|Stays unchanged|The applied field reduces the barrier.",
    "A Zener diode is mainly used as a|Voltage regulator|Amplifier|Oscillator|Switch for AC|It works in reverse breakdown.",
    "An LED emits light when it is|Forward biased|Reverse biased|Unbiased|Heated|Electron-hole recombination releases photons.",
    "A rectifier converts|AC to DC|DC to AC|High voltage to low voltage|Heat to current|A p-n junction conducts in one direction.",
    "In an n-type semiconductor the majority carriers are|Electrons|Holes|Protons|Neutrons|It is doped with pentavalent atoms.",
    "The universal gates are|NAND and NOR|AND and OR|XOR and XNOR|NOT and AND|Any gate can be built from them.",
    "The output of a NOT gate when the input is 1 is|0|1|Undefined|High impedance|A NOT gate inverts its input.",
    "A p-type semiconductor is made by doping silicon with|Trivalent atoms|Pentavalent atoms|Tetravalent atoms|Noble gas atoms|Trivalent dopants create holes.",
    "In a transistor the base region is|Very thin and lightly doped|Thick and heavily doped|Made of metal|Larger than the collector|A thin base lets carriers pass on to the collector."]

@T("Experimental Skills")
def _(c):
    p, n = pick([("0.5", 50), ("0.5", 100), ("1", 50), ("1", 100)])
    return Q(c, f"A screw gauge has a pitch of {p} mm and {n} divisions on the circular scale. Its least count is", F(p)/n, "mm", "easy", "Least count = pitch / number of divisions.")
@T("Experimental Skills")
def _(c):
    n = pick([10, 20, 50])
    return Q(c, f"In a vernier caliper 1 main scale division = 1 mm and {n} vernier divisions coincide with {n-1} main scale divisions. The least count is", F(1, n), "mm", "easy", "Least count = 1 MSD - 1 VSD = 1/n mm.")
@T("Experimental Skills")
def _(c):
    p, q, x, y = pick([1, 2, 3]), pick([1, 2, 3]), pick([1, 2, 3]), pick([1, 2, 3])
    pw = lambda s, k: s if k == 1 else f"{s}^{k}"
    return Q(c, f"A quantity Q = {pw('a', p)} {pw('b', q)}. If a and b are measured with errors of {x}% and {y}%, the maximum percentage error in Q is", p*x+q*y, "%", "medium", f"Error = {p} x {x} + {q} x {y} = {p*x+q*y}%.")
@T("Experimental Skills")
def _(c):
    s, n = pick([("2.50", 3), ("0.0034", 2), ("3.00", 3), ("0.0500", 3), ("1.2 x 10^3", 2), ("0.450", 3), ("5.00 x 10^2", 3), ("40.0", 3)])
    return Q(c, f"The number of significant figures in {s} is", n, "", "easy", "Leading zeros do not count; trailing zeros after a decimal point do.", wrongs=[1, 2, 3, 4, 5])
@T("Experimental Skills")
def _(c):
    r, z = pick(["5.28", "4.36", "6.50", "3.14"]), pick(["0.02", "0.04", "0.06"])
    return Q(c, f"A vernier caliper has a positive zero error of {z} mm. A reading of {r} mm is observed. The correct reading is", F(r)-F(z), "mm", "easy", "Correct reading = observed reading - zero error.")

# ============================== CHEMISTRY ==============================
@T("Chemical Thermodynamics")
def _(c):
    h, s, t = pick([-40, -20, 50, -100, 30]), pick([-100, 100, 200, -50]), pick([300, 400, 500])
    v = h - F(t*s, 1000)
    return Q(c, f"For a reaction Delta H = {h} kJ and Delta S = {s} J/K. At {t} K, Delta G is", v, "kJ", "medium", f"Delta G = Delta H - T Delta S = {h} - {t} x {s}/1000 = {N(v)} kJ.")
@T("Chemical Thermodynamics")
def _(c):
    p, r = pick([-200, -300, -500, 100]), pick([-100, -50, 200, 0])
    return Q(c, f"The sum of enthalpies of formation of the products is {p} kJ and that of the reactants is {r} kJ. Delta H of the reaction is", p-r, "kJ", "easy", "Delta H = sum(products) - sum(reactants).")
@T("Chemical Thermodynamics")
def _(c):
    q, w = pick([100, 200, 500]), pick([-50, -100, 50, 100])
    return Q(c, f"A system absorbs {q} J of heat and work of {w} J is done on it (IUPAC sign convention). The change in internal energy is", q+w, "J", "easy", "Delta U = q + w.")
@T("Chemical Thermodynamics")
def _(c):
    m, dt = pick([50, 100, 200]), pick([5, 10, 20])
    return Q(c, f"The heat needed to raise the temperature of {m} g of water by {dt} K (specific heat 4.2 J/g K) is", F("4.2")*m*dt, "J", "easy", "q = m c dT.")
@T("Chemical Thermodynamics")
def _(c):
    p, dv = pick([1, 2, 5]), pick([2, 3, 10])
    return Q(c, f"A gas expands by {dv} L against a constant pressure of {p} atm. The work done by the gas is", p*dv, "L atm", "easy", "w = P dV.")
@T("Chemical Thermodynamics")
def _(c):
    q, t = pick([3000, 6000, 9000, 12000]), pick([100, 300])
    return Q(c, f"{q} J of heat is absorbed reversibly at {t} K. The entropy change is", F(q, t), "J/K", "easy", "Delta S = q_rev/T.")

@T("Solutions")
def _(c):
    n, v = pick(["0.2", "0.5", "1", "2"]), pick(["0.5", "2", "4", "0.25"])
    return Q(c, f"{n} mol of solute is dissolved to make {v} L of solution. The molarity is", F(n)/F(v), "M", "easy", "Molarity = moles / litres of solution.")
@T("Solutions")
def _(c):
    n, k = pick(["0.2", "0.5", "1", "2"]), pick(["0.5", "0.25", "2", "4"])
    return Q(c, f"{n} mol of solute is dissolved in {k} kg of solvent. The molality is", F(n)/F(k), "m", "easy", "Molality = moles / kg of solvent.")
@T("Solutions")
def _(c):
    a, b = pick([1, 2, 3]), pick([1, 2, 3, 4])
    return Q(c, f"A solution has {a} mol of A and {b} mol of B. The mole fraction of A is", F(a, a+b), "", "easy", "x_A = n_A/(n_A + n_B).")
@T("Solutions")
def _(c):
    k, m = pick(["0.5", "0.52"]), pick(["1", "2", "0.5"])
    return Q(c, f"A solvent has Kb = {k} K kg/mol. The boiling point elevation for a {m} molal solution is", F(k)*F(m), "K", "easy", "Delta Tb = Kb m.")
@T("Solutions")
def _(c):
    m = pick(["1", "2", "0.5", "0.2"])
    return Q(c, f"Water has Kf = 1.86 K kg/mol. The freezing point depression of a {m} molal solution (non-electrolyte) is", F("1.86")*F(m), "K", "easy", "Delta Tf = Kf m.")
@T("Solutions")
def _(c):
    x, p = pick(["0.2", "0.4", "0.5", "0.8"]), pick([100, 200, 400])
    return Q(c, f"The mole fraction of a liquid is {x} and its pure vapour pressure is {p} mm Hg. Its partial pressure over the ideal solution is", F(x)*p, "mm Hg", "easy", "Raoult's law: p = x p0.")
@T("Solutions")
def _(c):
    m1, v1, v2 = pick([2, 4, 6, 10]), pick([10, 20, 50]), pick([100, 200])
    return Q(c, f"{v1} mL of a {m1} M solution is diluted to {v2} mL. The new molarity is", F(m1*v1, v2), "M", "medium", "M1 V1 = M2 V2.")
@T("Solutions")
def _(c):
    nm, mm = pick([("NaOH", 40), ("KOH", 56), ("NaCl", 58.5), ("H2SO4", 98), ("CaCO3", 100)])
    M, V = pick(["0.1", "0.2", "0.5", "1"]), pick([100, 250, 500, 1000])
    v = F(M)*F(V)/1000*F(str(mm))
    return Q(c, f"The mass of {nm} (molar mass {mm} g/mol) needed to make {V} mL of a {M} M solution is", v, "g", "medium", "Mass = M x V(L) x molar mass.")

@T("Equilibrium")
def _(c):
    a, b, h = pick([(2, 1, 1), (4, 2, 2), (2, 2, 1), (4, 1, 2), (6, 3, 2), (3, 3, 1), (2, 1, 2)])
    return Q(c, f"For N2 + 3H2 <=> 2NH3 the equilibrium concentrations are [NH3] = {a} M, [N2] = {b} M and [H2] = {h} M. Kc is", F(a*a, b*h**3), "", "medium", f"Kc = [NH3]^2/([N2][H2]^3) = {a*a}/({b} x {h**3}) = {N(F(a*a, b*h**3))}.")
@T("Equilibrium")
def _(c):
    n = pick([1, 2, 3, 4, 5])
    return Q(c, f"The pH of a 10^-{n} M solution of the strong acid HCl is", n, "", "easy", "pH = -log[H+].", wrongs=[n+1, n-1 or 7, n+2, 14-n, 7])
@T("Equilibrium")
def _(c):
    ph = pick([2, 3, 4, 5, 9, 10, 11, 12])
    return Q(c, f"A solution has pH {ph} at 25 degrees C. Its pOH is", 14-ph, "", "easy", "pH + pOH = 14.", wrongs=[ph, 14+ph, 7, abs(7-ph), ph+1])
@T("Equilibrium")
def _(c):
    n = pick([1, 2, 3, 4])
    return Q(c, f"The pH of a 10^-{n} M solution of the strong base NaOH at 25 degrees C is", 14-n, "", "medium", f"pOH = {n}, so pH = 14 - {n} = {14-n}.", wrongs=[n, 7, 14+n, 13-n, 15-n])
@T("Equilibrium")
def _(c):
    rx, dn = pick([("N2 + 3H2 <=> 2NH3", -2), ("PCl5 <=> PCl3 + Cl2", 1), ("H2 + I2 <=> 2HI", 0), ("2SO2 + O2 <=> 2SO3", -1), ("N2O4 <=> 2NO2", 1), ("CaCO3(s) <=> CaO(s) + CO2(g)", 1)])
    return Q(c, f"For the reaction {rx}, the value of Delta n (moles of gaseous products - moles of gaseous reactants) is", dn, "", "easy", "Count only gaseous species.", wrongs=[-2, -1, 0, 1, 2, 3])
@T("Equilibrium")
def _(c):
    q, k = pick([(2, 10), (5, 20), (50, 10), (100, 10), (4, 4), (1, 8)])
    d = "The reaction proceeds in the forward direction" if q < k else "The reaction proceeds in the backward direction" if q > k else "The system is at equilibrium"
    return S(c, f"For a reaction the reaction quotient Q = {q} and the equilibrium constant K = {k}. Which statement is correct?", d, ["The reaction proceeds in the forward direction", "The reaction proceeds in the backward direction", "The system is at equilibrium", "The reaction stops permanently"], "medium", "If Q < K the reaction goes forward, if Q > K it goes backward, and if Q = K it is at equilibrium.")
@T("Equilibrium")
def _(c):
    p = pick(["4", "4.75", "5", "7"])
    return Q(c, f"A buffer contains equal concentrations of a weak acid (pKa = {p}) and its salt. Its pH is", p, "", "medium", "Henderson-Hasselbalch: pH = pKa + log([salt]/[acid]) = pKa.", wrongs=[F(p)+1, F(p)-1, F(p)+2, 14-F(p)])

OX = [("Mn in KMnO4", "+7"), ("Cr in K2Cr2O7", "+6"), ("S in H2SO4", "+6"), ("N in HNO3", "+5"), ("Cl in HClO4", "+7"), ("C in CO2", "+4"), ("Fe in Fe2O3", "+3"), ("P in H3PO4", "+5"), ("S in Na2S2O3", "+2"), ("N in NH4+", "-3"), ("Mn in MnO2", "+4"), ("O in H2O2", "-1"), ("Fe in FeO", "+2"), ("S in SO2", "+4"), ("Cr in CrO4 2-", "+6")]
for _a, _b in OX:
    TEMPLATES.setdefault("Redox Reactions and Electrochemistry", []).append(
        lambda a=_a, b=_b: S("Redox Reactions and Electrochemistry", f"The oxidation state of {a} is", b, ["-3", "-2", "-1", "0", "+1", "+2", "+3", "+4", "+5", "+6", "+7"], "easy", "The oxidation states in a species add up to its overall charge."))
@T("Redox Reactions and Electrochemistry")
def _(c):
    i, t = pick([1, 2, 5, 10]), pick([965, 1930, 4825, 9650])
    return Q(c, f"A current of {i} A passes through an electrolyte for {t} s (F = 96500 C/mol). The moles of electrons passed is", F(i*t, 96500), "mol", "medium", "Moles of electrons = I t / F.")
@T("Redox Reactions and Electrochemistry")
def _(c):
    ea = [("Cu2+/Cu", "0.34"), ("Ag+/Ag", "0.80"), ("Zn2+/Zn", "-0.76"), ("Fe2+/Fe", "-0.44"), ("Ni2+/Ni", "-0.25"), ("Mg2+/Mg", "-2.37")]
    (n1, e1), (n2, e2) = sorted(R.sample(ea, 2), key=lambda x: -float(x[1]))
    return Q(c, f"E0 of {n1} = {e1} V and E0 of {n2} = {e2} V. The E0 of the cell in which {n1} is the cathode is", F(e1)-F(e2), "V", "medium", "E0 cell = E0 cathode - E0 anode.")
@T("Redox Reactions and Electrochemistry")
def _(c):
    nm, M, n = pick([("Cu", "63.5", 2), ("Ag", "108", 1), ("Al", "27", 3), ("Na", "23", 1), ("Mg", "24", 2)])
    f = pick([1, 2, 3, 6])
    return Q(c, f"The mass of {nm} (molar mass {M} g/mol, ion charge +{n}) deposited by {f} faraday of charge is", F(M)*f/n, "g", "medium", "Mass = (molar mass/n) x faradays passed.")

@T("Chemical Kinetics")
def _(c):
    k = pick(["0.0693", "0.0231", "0.00693", "0.0462"])
    return Q(c, f"A first-order reaction has rate constant {k} per second. Its half-life is", F("0.693")/F(k), "s", "easy", "t1/2 = 0.693/k.")
@T("Chemical Kinetics")
def _(c):
    t, n = pick([10, 20, 30, 50]), pick([2, 3, 4, 5])
    return Q(c, f"A first-order reaction has a half-life of {t} min. The fraction of reactant left after {t*n} min is", F(1, 2**n), "", "easy", f"{n} half-lives have passed.")
@T("Chemical Kinetics")
def _(c):
    n = pick([0, 1, 2, 3])
    return Q(c, f"The rate of a reaction is proportional to [A]^{n}. If the concentration of A is doubled, the rate becomes how many times?", 2**n, "times", "easy", f"Rate becomes 2^{n} times.", wrongs=[1, 2, 4, 8, 16])
@T("Chemical Kinetics")
def _(c):
    o, u = pick([(0, "mol L^-1 s^-1"), (1, "s^-1"), (2, "L mol^-1 s^-1"), (3, "L^2 mol^-2 s^-1")])
    return S(c, f"The unit of the rate constant of a reaction of order {o} is", u, ["mol L^-1 s^-1", "s^-1", "L mol^-1 s^-1", "L^2 mol^-2 s^-1"], "medium", "Unit of k = (mol/L)^(1 - n) per second.")
@T("Chemical Kinetics")
def _(c):
    p, n = pick([("50%", 1), ("75%", 2), ("87.5%", 3), ("93.75%", 4)]); t = pick([10, 20, 30])
    return Q(c, f"A first-order reaction has a half-life of {t} min. The time taken for {p} completion is", n*t, "min", "medium", f"{p} completion takes {n} half-lives.")

def grp(z): return 1 if z == 1 else 18 if z == 2 else z-2 if z <= 4 else z+8 if z <= 10 else z-10 if z <= 12 else z if z <= 18 else z-18
@T("Classification of Elements and Periodicity")
def _(c):
    z = pick(list(range(3, 37)))
    return Q(c, f"The element with atomic number {z} belongs to which group of the periodic table?", grp(z), "", "easy", "Use the electronic configuration to find the group.", wrongs=[g for g in range(1, 19)])
@T("Classification of Elements and Periodicity")
def _(c):
    z = pick(list(range(3, 55)))
    p = 2 if z <= 10 else 3 if z <= 18 else 4 if z <= 36 else 5
    return Q(c, f"The element with atomic number {z} belongs to which period?", p, "", "easy", "Period = the highest principal quantum number occupied.", wrongs=[2, 3, 4, 5, 6])
@T("Classification of Elements and Periodicity")
def _(c):
    z = pick(list(range(3, 21))); g = grp(z); v = g if g <= 2 else g-10
    return Q(c, f"The number of valence electrons in the element with atomic number {z} is", v, "", "easy", "Count the electrons in the outermost shell.", wrongs=[1, 2, 3, 4, 5, 6, 7, 8])
FACTS["Classification of Elements and Periodicity"] = [
    "Which has the largest atomic radius?|Rb|Li|Na|K|Atomic radius increases down a group.",
    "Which element has the highest first ionisation energy?|He|Ne|H|Li|Helium has the smallest, most tightly held electron cloud.",
    "Which element is the most electronegative?|F|Cl|O|N|Fluorine has the highest electronegativity.",
    "Which ion has the smallest radius among isoelectronic Na+, Mg2+, Al3+ and F-?|Al3+|Na+|Mg2+|F-|Higher nuclear charge pulls the same electrons closer.",
    "Which of these oxides is amphoteric?|Al2O3|Na2O|SO3|CO2|Al2O3 reacts with both acids and bases."]

BO = [("H2", "1"), ("He2", "0"), ("Li2", "1"), ("B2", "1"), ("C2", "2"), ("N2", "3"), ("O2", "2"), ("F2", "1"), ("O2+", "2.5"), ("O2-", "1.5"), ("N2+", "2.5"), ("CO", "3"), ("NO", "2.5"), ("CN-", "3")]
for _a, _b in BO:
    TEMPLATES.setdefault("Chemical Bonding and Molecular Structure", []).append(
        lambda a=_a, b=_b: S("Chemical Bonding and Molecular Structure", f"The bond order of {a} according to molecular orbital theory is", b, ["0", "0.5", "1", "1.5", "2", "2.5", "3"], "medium", "Bond order = (bonding electrons - antibonding electrons)/2."))
HY = [("CH4", "sp3"), ("BF3", "sp2"), ("BeCl2", "sp"), ("NH3", "sp3"), ("H2O", "sp3"), ("SF6", "sp3d2"), ("PCl5", "sp3d"), ("XeF4", "sp3d2"), ("C in C2H4", "sp2"), ("C in C2H2", "sp"), ("C in CO2", "sp"), ("S in SO2", "sp2"), ("ClF3", "sp3d"), ("NH4+", "sp3")]
for _a, _b in HY:
    TEMPLATES.setdefault("Chemical Bonding and Molecular Structure", []).append(
        lambda a=_a, b=_b: S("Chemical Bonding and Molecular Structure", f"The hybridisation of the central atom in {a} is" if " in " not in a else f"The hybridisation of {a} is", b, ["sp", "sp2", "sp3", "sp3d", "sp3d2", "sp3d3"], "easy", "Hybridisation = (bond pairs + lone pairs) on the central atom."))
SH = [("NH3", "pyramidal"), ("H2O", "bent"), ("BF3", "trigonal planar"), ("CH4", "tetrahedral"), ("SF6", "octahedral"), ("PCl5", "trigonal bipyramidal"), ("BeCl2", "linear"), ("XeF4", "square planar"), ("ClF3", "T-shaped"), ("SF4", "see-saw"), ("CO2", "linear"), ("IF5", "square pyramidal")]
for _a, _b in SH:
    TEMPLATES.setdefault("Chemical Bonding and Molecular Structure", []).append(
        lambda a=_a, b=_b: S("Chemical Bonding and Molecular Structure", f"The shape of the {a} molecule is", b, [x for _, x in SH], "easy", "Use VSEPR theory: count bond pairs and lone pairs."))

ION = [("Ti3+", 1), ("V3+", 2), ("Cr3+", 3), ("Mn2+", 5), ("Fe3+", 5), ("Fe2+", 4), ("Co2+", 3), ("Ni2+", 2), ("Cu2+", 1), ("Zn2+", 0)]
for _a, _b in ION:
    TEMPLATES.setdefault("d- and f-Block Elements", []).append(
        lambda a=_a, b=_b: S("d- and f-Block Elements", f"The number of unpaired electrons in {a} (weak-field, high-spin) is", b, [0, 1, 2, 3, 4, 5], "medium", "Fill the d orbitals singly first (Hund's rule)."))
    TEMPLATES["d- and f-Block Elements"].append(
        lambda a=_a, b=_b: S("d- and f-Block Elements", f"The spin-only magnetic moment of {a} is", ("%.2f" % math.sqrt(b*(b+2))) + " BM" if b else "0 BM", [("%.2f" % math.sqrt(k*(k+2))) + " BM" if k else "0 BM" for k in range(6)], "medium", "mu = sqrt(n(n+2)) BM, where n is the number of unpaired electrons."))
CF = [("Cu", "[Ar] 3d10 4s1"), ("Cr", "[Ar] 3d5 4s1"), ("Zn", "[Ar] 3d10 4s2"), ("Fe", "[Ar] 3d6 4s2"), ("Mn", "[Ar] 3d5 4s2"), ("Ni", "[Ar] 3d8 4s2")]
for _a, _b in CF:
    TEMPLATES["d- and f-Block Elements"].append(
        lambda a=_a, b=_b: S("d- and f-Block Elements", f"The ground-state electronic configuration of {a} is", b, [x for _, x in CF], "medium", "Half-filled and fully-filled d subshells are extra stable."))

CO = [("[Fe(CN)6]3-", "+3"), ("[Co(NH3)6]3+", "+3"), ("[Cu(NH3)4]2+", "+2"), ("K4[Fe(CN)6]", "+2"), ("[Ni(CO)4]", "0"), ("[Pt(NH3)2Cl2]", "+2"), ("[Cr(H2O)6]3+", "+3"), ("[CoCl4]2-", "+2"), ("K3[Fe(CN)6]", "+3")]
for _a, _b in CO:
    TEMPLATES.setdefault("Coordination Compounds", []).append(
        lambda a=_a, b=_b: S("Coordination Compounds", f"The oxidation state of the central metal in {a} is", b, ["0", "+1", "+2", "+3", "+4"], "medium", "Sum of the charges of the metal and ligands equals the charge on the complex."))
CN = [("[Fe(CN)6]3-", 6), ("[Cu(NH3)4]2+", 4), ("[Co(en)3]3+", 6), ("[Ni(CO)4]", 4), ("[Pt(NH3)2Cl2]", 4), ("[Ag(NH3)2]+", 2), ("[Co(NH3)5Cl]2+", 6)]
for _a, _b in CN:
    TEMPLATES["Coordination Compounds"].append(
        lambda a=_a, b=_b: S("Coordination Compounds", f"The coordination number of the central metal in {a} is", b, [2, 3, 4, 5, 6, 8], "easy", "Coordination number = number of donor atoms attached to the metal."))
for _a, _b in [("en", 2), ("EDTA", 6), ("oxalate", 2), ("CN-", 1), ("NH3", 1), ("bipyridine", 2)]:
    TEMPLATES["Coordination Compounds"].append(
        lambda a=_a, b=_b: S("Coordination Compounds", f"The denticity of the ligand {a} is", b, [1, 2, 3, 4, 6], "easy", "Denticity = number of donor atoms that bind to the metal."))

@T("Purification and Characterisation of Organic Compounds")
def _(c):
    k, m = pick([1, 2, 3]), pick(["0.2", "0.3", "0.4", "0.6"])
    return Q(c, f"{m} g of an organic compound gives {N(F('0.44')*k)} g of CO2 on combustion. The percentage of carbon is", F(12*k)/F(m), "%", "medium", "Carbon in CO2 = (12/44) x mass of CO2; % C = carbon mass / sample mass x 100.")
@T("Purification and Characterisation of Organic Compounds")
def _(c):
    k, m = pick([1, 2, 3]), pick(["0.2", "0.3", "0.4", "0.6"])
    return Q(c, f"{m} g of an organic compound gives {N(F('0.18')*k)} g of water on combustion. The percentage of hydrogen is", F(2*k)/F(m), "%", "medium", "Hydrogen in H2O = (2/18) x mass of water; % H = hydrogen mass / sample mass x 100.")
@T("Purification and Characterisation of Organic Compounds")
def _(c):
    a, b = pick([(2, 5), (3, 6), (4, 8), (3, 10), (6, 8)])
    return Q(c, f"In chromatography a compound moves {a} cm while the solvent front moves {b} cm. The Rf value is", F(a, b), "", "easy", "Rf = distance moved by the compound / distance moved by the solvent.")
FACTS["Purification and Characterisation of Organic Compounds"] = [
    "Which method is used to separate liquids with a large difference in boiling points?|Simple distillation|Crystallisation|Sublimation|Filtration|The lower-boiling liquid distils first.",
    "Steam distillation is used for substances that are|Steam volatile and immiscible with water|Soluble in water|Non-volatile|Ionic solids|They distil below their own boiling point.",
    "In Lassaigne's test nitrogen is detected as|Prussian blue|Violet colour|White precipitate|Yellow precipitate|Sodium cyanide forms ferrocyanide and then Prussian blue.",
    "Sulphur in Lassaigne's extract gives a violet colour with|Sodium nitroprusside|Silver nitrate|Lead acetate paper|Ferric chloride|Sodium nitroprusside forms a violet complex with sulphide.",
    "The Kjeldahl method is used to estimate|Nitrogen|Carbon|Halogens|Sulphur|Nitrogen is converted to ammonium sulphate.",
    "The Carius method is used to estimate|Halogens and sulphur|Nitrogen only|Carbon and hydrogen|Oxygen|The compound is heated with fuming nitric acid.",
    "Which technique separates compounds based on their different adsorption on a solid?|Chromatography|Distillation|Crystallisation|Sublimation|Different adsorption gives different Rf values.",
    "A solid that changes directly into vapour on heating can be purified by|Sublimation|Crystallisation|Distillation|Filtration|Camphor, naphthalene and iodine sublime."]

# ===================== CHEMISTRY: fact-based chapters =====================
# Format of each line:  question|right answer|wrong 1|wrong 2|wrong 3|short explanation
FACTS["p-Block Elements"] = [
    "The gas known as laughing gas is|N2O|NO2|N2O5|NH3|Nitrous oxide (N2O) is called laughing gas.",
    "The chemical formula of bleaching powder is|CaOCl2|CaCl2|CaCO3|Ca(OH)2|Bleaching powder is calcium oxychloride.",
    "The catalyst used in the Contact process for sulphuric acid is|V2O5|Fe|Ni|Pt gauze|Vanadium pentoxide converts SO2 to SO3.",
    "The catalyst used in the Haber process is|Iron|Vanadium pentoxide|Nickel|Platinum|Finely divided iron with promoters is used.",
    "The strongest oxoacid among these is|HClO4|HClO3|HClO2|HOCl|Acid strength rises with the oxidation state of chlorine.",
    "The noble gas with the lowest boiling point is|Helium|Neon|Argon|Xenon|Helium has the weakest van der Waals forces.",
    "The most electronegative element is|Fluorine|Chlorine|Oxygen|Nitrogen|Fluorine has the highest electronegativity.",
    "The shape of XeF4 is|Square planar|Tetrahedral|Octahedral|See-saw|Xe has 4 bond pairs and 2 lone pairs.",
    "Which allotrope of carbon conducts electricity?|Graphite|Diamond|Silica|Quartz|Graphite has delocalised electrons between layers.",
    "The brown ring test is used to detect|Nitrate|Sulphate|Chloride|Carbonate|The brown ring is [Fe(H2O)5NO]2+.",
    "Borax has the formula|Na2B4O7.10H2O|Na2CO3.10H2O|NaBO2|H3BO3|Borax is sodium tetraborate decahydrate.",
    "Which of these is an interhalogen compound?|ClF3|HCl|NaCl|Cl2O|ClF3 contains two different halogens.",
    "The oxidation state of phosphorus in H3PO4 is|+5|+3|+4|+1|3(+1) + x + 4(-2) = 0, so x = +5."]
FACTS["Basic Principles of Organic Chemistry"] = [
    "The IUPAC name of CH3CH2CH2OH is|Propan-1-ol|Propan-2-ol|Ethanol|Butan-1-ol|Three carbons with OH on carbon 1.",
    "The IUPAC name of CH3COCH3 is|Propanone|Propanal|Propan-2-ol|Ethanone|Acetone is propanone.",
    "The IUPAC name of CH3CHO is|Ethanal|Methanal|Propanal|Ethanol|Two carbons with an aldehyde group.",
    "The IUPAC name of (CH3)2CHCH3 is|2-Methylpropane|Butane|2-Methylbutane|Propane|The longest chain has 3 carbons with a methyl on C2.",
    "The number of structural isomers of C4H10 is|2|1|3|4|Butane and 2-methylpropane.",
    "The number of structural isomers of C5H12 is|3|2|4|5|Pentane, 2-methylbutane and 2,2-dimethylpropane.",
    "The most stable carbocation among these is|Tertiary|Secondary|Primary|Methyl|Hyperconjugation and the +I effect stabilise it most.",
    "Which group shows the +I effect?|Methyl|Nitro|Cyano|Chloro|Alkyl groups donate electron density.",
    "The hybridisation of each carbon in ethene is|sp2|sp|sp3|sp3d|Each carbon forms three sigma bonds and one pi bond.",
    "A species that is electron rich and attacks a positive centre is a|Nucleophile|Electrophile|Free radical|Carbocation|Nucleophiles donate an electron pair.",
    "The functional group of carboxylic acids is|-COOH|-CHO|-OH|-CO-|It is the carboxyl group.",
    "The general formula of the alkane series is|CnH2n+2|CnH2n|CnH2n-2|CnHn|Alkanes are saturated hydrocarbons.",
    "The IUPAC name of CH2=CH-CH3 is|Propene|Propane|Propyne|Ethene|Three carbons with a double bond."]
HC = [("CH4", 4, 0), ("C2H6", 7, 0), ("C2H4", 5, 1), ("C2H2", 3, 2), ("C3H6 (propene)", 8, 1), ("C6H6 (benzene)", 12, 3), ("C3H8", 10, 0), ("propyne", 6, 2), ("butane", 13, 0)]
for _n, _s, _p in HC:
    TEMPLATES.setdefault("Hydrocarbons", []).append(lambda n=_n, v=_s: S("Hydrocarbons", f"The number of sigma bonds in {n} is", v, list(range(0, 15)), "medium", "Count every single bond, plus one sigma bond in each double or triple bond."))
    TEMPLATES["Hydrocarbons"].append(lambda n=_n, v=_p: S("Hydrocarbons", f"The number of pi bonds in {n} is", v, [0, 1, 2, 3, 4], "medium", "A double bond has one pi bond and a triple bond has two."))
FACTS["Hydrocarbons"] = [
    "Propene reacts with HBr (no peroxide) to give mainly|2-Bromopropane|1-Bromopropane|Propane|Allyl bromide|Markovnikov's rule: H adds to the carbon with more hydrogens.",
    "Hydration of ethyne with HgSO4 and dilute H2SO4 gives|Ethanal|Ethanol|Ethene|Ethanoic acid|The enol tautomerises to the aldehyde.",
    "Nitration of benzene with conc. HNO3 and conc. H2SO4 gives|Nitrobenzene|Aniline|Phenol|Benzoic acid|NO2+ is the electrophile.",
    "Which hydrocarbon decolourises bromine water?|Ethene|Ethane|Methane|Benzene|Alkenes add Br2 across the double bond.",
    "Alkyl halides react with sodium in dry ether in the|Wurtz reaction|Friedel-Crafts reaction|Sandmeyer reaction|Cannizzaro reaction|The product is a higher alkane.",
    "Ozonolysis of ethene followed by Zn and water gives|Methanal|Ethanal|Ethanol|Carbon dioxide|Each CH2 end becomes HCHO.",
    "The number of pi electrons in benzene is|6|3|4|12|The aromatic sextet is delocalised over the ring.",
    "Acetylene is prepared by the hydrolysis of|Calcium carbide|Calcium carbonate|Aluminium carbide|Sodium acetate|CaC2 + 2H2O gives C2H2.",
    "The most acidic hydrocarbon among these is|Ethyne|Ethene|Ethane|Methane|The sp carbon is the most electronegative.",
    "Anti-Markovnikov addition of HBr to propene happens in the presence of|Peroxides|Aqueous KOH|Anhydrous AlCl3|Zinc dust|The reaction follows a free-radical mechanism."]
FACTS["Organic Compounds Containing Halogens"] = [
    "Chloroform has the formula|CHCl3|CH2Cl2|CCl4|CH3Cl|Chloroform is trichloromethane.",
    "Freon-12 is|CCl2F2|CCl4|CHCl3|CF4|It is dichlorodifluoromethane.",
    "Which alkyl halide undergoes SN1 reaction fastest?|Tertiary butyl chloride|Isopropyl chloride|Ethyl chloride|Methyl chloride|The tertiary carbocation is the most stable.",
    "Which type of substitution is favoured for primary alkyl halides?|SN2|SN1|E1|Free radical addition|There is less steric hindrance for backside attack.",
    "Ethyl chloride reacts with aqueous KOH to give|Ethanol|Ethene|Ethane|Ethanoic acid|OH replaces Cl by substitution.",
    "Ethyl chloride reacts with alcoholic KOH to give|Ethene|Ethanol|Ethane|Ethyne|Dehydrohalogenation is an elimination reaction.",
    "The Finkelstein reaction uses|NaI in dry acetone|AgF|Copper powder|Zinc dust|It converts alkyl chlorides or bromides to iodides.",
    "The Swarts reaction is used to prepare|Alkyl fluorides|Alkyl iodides|Alkyl chlorides|Alkenes|Alkyl chlorides react with AgF or Hg2F2.",
    "Which carbon-halogen bond is the weakest?|C-I|C-Br|C-Cl|C-F|Bond strength decreases down the group.",
    "Chlorobenzene is less reactive than ethyl chloride towards nucleophilic substitution because|Resonance gives the C-Cl bond partial double bond character|It has no chlorine atom|Chlorine is not electronegative|The ring is non-planar|The C-Cl bond in chlorobenzene is shorter and stronger."]
FACTS["Organic Compounds Containing Oxygen"] = [
    "Which test is given by aldehydes but not by ketones?|Tollens' test|Iodoform test|Lucas test|Brady's test|Aldehydes reduce the silver complex to a silver mirror.",
    "Which compound gives a positive iodoform test?|Propanone|Propanal|Methanol|Benzaldehyde|It has the CH3-CO- group.",
    "The Cannizzaro reaction is given by|Methanal|Ethanal|Propanone|Propanal|Aldehydes with no alpha hydrogen undergo it.",
    "Phenol gives a violet colour with|Neutral FeCl3|Fehling's solution|Tollens' reagent|Lucas reagent|It is the characteristic test for phenols.",
    "The Lucas reagent is|Conc. HCl and anhydrous ZnCl2|Dilute HCl and zinc|NaOH and iodine|Ammoniacal AgNO3|It distinguishes primary, secondary and tertiary alcohols.",
    "Oxidation of ethanol with acidified K2Cr2O7 first gives|Ethanal|Ethanoic acid|Ethene|Ethane|A primary alcohol gives an aldehyde and then an acid.",
    "Which is the strongest acid among these?|Ethanoic acid|Phenol|Ethanol|Water|Carboxylic acids are stronger than phenols and alcohols.",
    "Esterification is the reaction of a carboxylic acid with|An alcohol|An amine|An alkene|Ammonia|Acid plus alcohol gives ester plus water.",
    "Aldol condensation needs the carbonyl compound to have|Alpha hydrogen|A benzene ring|A halogen|No hydrogen|The alpha hydrogen forms the enolate.",
    "The reagent that reduces RCOOH to RCH2OH is|LiAlH4|PCC|Tollens' reagent|Fehling's reagent|LiAlH4 is a strong reducing agent.",
    "Williamson synthesis is used to prepare|Ethers|Esters|Alkanes|Ketones|An alkoxide reacts with an alkyl halide."]
FACTS["Organic Compounds Containing Nitrogen"] = [
    "The carbylamine test is given by|Primary amines|Secondary amines|Tertiary amines|Amides|RNH2 with CHCl3 and KOH gives a foul-smelling isocyanide.",
    "The Hoffmann bromamide reaction converts an amide to an amine with|One carbon atom less|One carbon atom more|The same number of carbons|Two carbons less|The carbonyl carbon is lost as carbonate.",
    "Gabriel phthalimide synthesis is used to prepare|Primary aliphatic amines|Secondary amines|Tertiary amines|Aniline|It gives pure primary aliphatic amines.",
    "Diazotisation of aniline is done at|0 to 5 degrees C|50 degrees C|100 degrees C|25 degrees C|Diazonium salts decompose at higher temperatures.",
    "Aniline reacts with bromine water to give|2,4,6-Tribromoaniline|4-Bromoaniline|2-Bromoaniline|No reaction|The -NH2 group strongly activates the ring.",
    "Nitrobenzene is reduced to aniline by|Sn and conc. HCl|Br2 and FeBr3|Conc. H2SO4|Cl2 in UV light|Tin and HCl reduce the nitro group.",
    "In aqueous solution the strongest base among these is|(C2H5)2NH|(C2H5)3N|C2H5NH2|NH3|It balances the +I effect and solvation.",
    "Hinsberg's reagent is|Benzenesulphonyl chloride|Benzoyl chloride|Acetyl chloride|Nitrous acid|It distinguishes primary, secondary and tertiary amines.",
    "Aniline is less basic than ammonia because|The lone pair is delocalised into the ring|It has no lone pair|It is non-polar|It is a solid|Resonance reduces the availability of the lone pair.",
    "The functional group of amides is|-CONH2|-NH2|-NO2|-CN|A carbonyl group is attached to nitrogen."]
FACTS["Biomolecules"] = [
    "Sucrose on hydrolysis gives|Glucose and fructose|Glucose and galactose|Two glucose molecules|Fructose only|Sucrose is a disaccharide of glucose and fructose.",
    "Lactose is made of|Glucose and galactose|Glucose and fructose|Two glucose units|Galactose and fructose|It is milk sugar.",
    "The linkage between two amino acids in a protein is the|Peptide bond|Glycosidic bond|Ester bond|Hydrogen bond|It is a -CO-NH- link.",
    "Which base is present in RNA but not in DNA?|Uracil|Thymine|Adenine|Guanine|RNA has uracil in place of thymine.",
    "Deficiency of vitamin C causes|Scurvy|Rickets|Beri-beri|Night blindness|Vitamin C is ascorbic acid.",
    "Deficiency of vitamin D causes|Rickets|Scurvy|Pellagra|Beri-beri|Vitamin D helps calcium absorption.",
    "Starch is a polymer of|Alpha-glucose|Beta-glucose|Fructose|Galactose|Cellulose is the beta-glucose polymer.",
    "In DNA, adenine pairs with|Thymine|Guanine|Cytosine|Uracil|They form two hydrogen bonds.",
    "The molecular formula of glucose is|C6H12O6|C12H22O11|C6H10O5|C5H10O5|Glucose is a hexose sugar.",
    "Enzymes are mostly|Proteins|Carbohydrates|Lipids|Nucleic acids|They are biological catalysts.",
    "Vitamin K is needed for|Blood clotting|Night vision|Calcium absorption|Red blood cell formation|It helps make clotting factors."]
FACTS["Principles Related to Practical Chemistry"] = [
    "In permanganate titrations the end point is shown by|A permanent faint pink colour|Disappearance of the pink colour|A blue colour|A yellow colour|KMnO4 is a self-indicator.",
    "Mohr's salt is|FeSO4.(NH4)2SO4.6H2O|FeSO4.7H2O|Fe2(SO4)3|(NH4)2SO4.Al2(SO4)3.24H2O|It is a stable source of Fe2+.",
    "Cu2+ ions with excess ammonia give a|Deep blue solution|Red precipitate|Green precipitate|Yellow solution|[Cu(NH3)4]2+ is deep blue.",
    "Fe3+ ions with potassium thiocyanate give a|Blood red colour|White precipitate|Yellow precipitate|No change|[Fe(SCN)]2+ is blood red.",
    "The flame colour of sodium salts is|Golden yellow|Brick red|Apple green|Crimson|Sodium emits light near 589 nm.",
    "Calcium salts give a flame colour that is|Brick red|Golden yellow|Lilac|Apple green|It is characteristic of calcium.",
    "A white precipitate with BaCl2 that is insoluble in dilute HCl indicates|Sulphate|Carbonate|Sulphite|Nitrate|BaSO4 is insoluble in acid.",
    "Carbon dioxide turns lime water|Milky|Blue|Red|Green|Calcium carbonate forms.",
    "The white precipitate of AgCl dissolves in|Dilute NH4OH|Conc. HNO3|Dilute HCl|Water|It forms the soluble diammine silver complex.",
    "Iodide ions give a precipitate with AgNO3 that is|Yellow|White|Black|Blue|AgI is yellow.",
    "The suitable indicator for a strong acid against a weak base is|Methyl orange|Phenolphthalein|Starch|Potassium chromate|Its colour change lies in the acidic pH range.",
    "Ni2+ ions are detected using|Dimethylglyoxime|Potassium thiocyanate|Starch solution|Sodium nitroprusside|It gives a rose red precipitate."]

# ============================== MATHS ==============================
TR = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10), (7, 24, 25), (20, 21, 29)]
TD = [(1, 2, 2, 3), (2, 3, 6, 7), (4, 4, 7, 9), (2, 6, 9, 11), (6, 6, 7, 11), (1, 4, 8, 9)]

def cs(x, y):
    if y == 0: return str(x)
    im = "i" if abs(y) == 1 else f"{abs(y)}i"
    if x == 0: return ("-" if y < 0 else "") + im
    return f"{x} {'+' if y > 0 else '-'} {im}"

C = "Sets Relations and Functions"
@T(C)
def _(c):
    a, b, i = pick([10, 12, 15, 20, 25]), pick([8, 10, 14, 18]), pick([2, 3, 4, 5])
    return Q(c, f"If n(A) = {a}, n(B) = {b} and n(A ∩ B) = {i}, then n(A ∪ B) is", a+b-i, "", "easy", f"n(A ∪ B) = n(A) + n(B) - n(A ∩ B) = {a+b-i}.")
@T(C)
def _(c):
    n, k = pick([3, 4, 5, 6, 7]), pick(["subsets", "proper subsets"])
    return Q(c, f"The number of {k} of a set with {n} elements is", 2**n - (k == "proper subsets"), "", "easy", "A set with n elements has 2^n subsets, one of which is the set itself.")
@T(C)
def _(c):
    m, n = pick([2, 3, 4, 5]), pick([3, 4, 6, 7])
    return Q(c, f"If n(A) = {m} and n(B) = {n}, the number of elements in A × B is", m*n, "", "easy", "n(A × B) = n(A) x n(B).")
@T(C)
def _(c):
    a, b, x = pick([2, 3, 4]), pick([-1, 1, 2, 5]), pick([1, 2, 3, 4])
    return Q(c, f"If f(x) = {a}x {'+' if b >= 0 else '-'} {abs(b)}, then f({x}) is", a*x+b, "", "easy", "Substitute the value of x.")
@T(C)
def _(c):
    a, b, x = pick([1, 2, 3, 5]), pick([2, 3, 4]), pick([1, 2, 3])
    if pick([0, 1]): return Q(c, f"If f(x) = x + {a} and g(x) = {b}x, then (f o g)({x}) is", b*x+a, "", "medium", "(f o g)(x) = f(g(x)) = g(x) + a.")
    return Q(c, f"If f(x) = x + {a} and g(x) = {b}x, then (g o f)({x}) is", b*(x+a), "", "medium", "(g o f)(x) = g(f(x)) = b(x + a).")

C = "Complex Numbers"
@T(C)
def _(c):
    a, b, h = pick(TR); s, t = pick([1, -1]), pick([1, -1])
    return Q(c, f"The modulus of the complex number {cs(s*a, t*b)} is", h, "", "easy", f"|z| = sqrt({a}^2 + {b}^2) = {h}.")
@T(C)
def _(c):
    a, b, p, d = [pick([1, 2, 3, -1, -2]) for _k in range(4)]
    r = cs(a*p - b*d, a*d + b*p)
    return S(c, f"({cs(a, b)})({cs(p, d)}) is equal to", r, [cs(a*p + b*d, a*d - b*p), cs(a*p - b*d, a*d - b*p), cs(a*p + b*d, a*d + b*p), cs(a*p - b*d, b*d + a*p)], "medium", "Use (a + bi)(c + di) = (ac - bd) + (ad + bc)i.")
@T(C)
def _(c):
    n = pick(list(range(5, 100)))
    return S(c, f"The value of i^{n} is", ["1", "i", "-1", "-i"][n % 4], ["1", "i", "-1", "-i"], "easy", "Powers of i repeat in a cycle of 4: i, -1, -i, 1.")
@T(C)
def _(c):
    a, b = pick([1, 2, 3, 4, 5]), pick([1, 2, 3, 4, 5, -1, -2])
    return S(c, f"The conjugate of {cs(a, b)} is", cs(a, -b), [cs(-a, b), cs(-a, -b), cs(b, a), cs(a, b+1)], "easy", "The conjugate changes the sign of the imaginary part.")
@T(C)
def _(c):
    e, r = pick([("(1 + i)^2", "2i"), ("(1 - i)^2", "-2i"), ("(1 + i)^4", "-4"), ("(1 - i)^4", "-4"), ("(1 + i)^8", "16"), ("(1 + i)^3", "-2 + 2i"), ("(1 - i)^3", "-2 - 2i")])
    return S(c, f"The value of {e} is", r, ["2i", "-2i", "-4", "4", "16", "-2 + 2i", "-2 - 2i", "2 + 2i", "8i"], "medium", "Expand step by step using (1 + i)^2 = 2i.")

C = "Quadratic Equations"
@T(C)
def _(c):
    r1, r2 = pick([1, 2, 3, 4, -1, -2, -3]), pick([5, 6, 7, -4, -5])
    return Q(c, f"The sum of the roots of x^2 - ({r1+r2})x + ({r1*r2}) = 0 is", r1+r2, "", "easy", "Sum of roots = -b/a.")
@T(C)
def _(c):
    a, b, d = pick([1, 2, 3]), pick([2, 4, 6, 5]), pick([1, 2, -3, -2])
    return Q(c, f"The discriminant of {a}x^2 + {b}x {'+' if d >= 0 else '-'} {abs(d)} = 0 is", b*b - 4*a*d, "", "easy", "D = b^2 - 4ac.")
@T(C)
def _(c):
    p, q = pick([1, 2, 3, 4]), pick([5, 6, 7, 8])
    return Q(c, f"The product of the roots of x^2 - ({p+q})x + {p*q} = 0 is", p*q, "", "easy", "Product of roots = c/a.")

C = "Matrices and Determinants"
@T(C)
def _(c):
    a, b, p, d = [pick(list(range(-3, 6))) for _k in range(4)]
    return Q(c, f"The determinant of the matrix with rows ({a}, {b}) and ({p}, {d}) is", a*d - b*p, "", "easy", "|A| = ad - bc.")
@T(C)
def _(c):
    k, d = pick([2, 3]), pick([2, 3, 5, -2])
    return Q(c, f"For a 2 x 2 matrix A with |A| = {d}, the value of |{k}A| is", k*k*d, "", "medium", "|kA| = k^n |A| for an n x n matrix.")
@T(C)
def _(c):
    v = [pick(list(range(-3, 6))) for _k in range(9)]
    return Q(c, f"The trace (sum of the diagonal elements) of the matrix with rows ({v[0]}, {v[1]}, {v[2]}), ({v[3]}, {v[4]}, {v[5]}), ({v[6]}, {v[7]}, {v[8]}) is", v[0]+v[4]+v[8], "", "easy", "Add the entries on the main diagonal.")
@T(C)
def _(c):
    a, b, x, y, p, q, r, s = [pick([1, 2, 3, 4, -1]) for _k in range(8)]
    return Q(c, f"For A with rows ({a}, {b}), ({x}, {y}) and B with rows ({p}, {q}), ({r}, {s}), the element in the first row and first column of AB is", a*p + b*r, "", "medium", "Multiply the first row of A by the first column of B.")
@T(C)
def _(c):
    a, d, b = pick([1, 2, 3]), pick([2, 4, 6]), pick([1, 2])
    return Q(c, f"For what value of k is the matrix with rows ({a}, {b}) and (k, {d}) singular?", F(a*d, b), "", "medium", f"|A| = {a*d} - {b}k = 0, so k = {N(F(a*d, b))}.")
@T(C)
def _(c):
    d = pick([2, 3, 4, 5])
    return Q(c, f"For a 3 x 3 matrix A with |A| = {d}, the value of |adj A| is", d*d, "", "medium", "|adj A| = |A|^(n-1).")

C = "Permutations and Combinations"
@T(C)
def _(c):
    n, r, k = pick([5, 6, 7, 8, 9, 10]), pick([2, 3]), pick(["C", "P"])
    return Q(c, f"The value of {n}{k}{r} is", math.comb(n, r) if k == "C" else math.perm(n, r), "", "easy", "nCr = n!/(r!(n-r)!) and nPr = n!/(n-r)!.")
@T(C)
def _(c):
    w = pick(["LEVEL", "BANANA", "APPLE", "BALLOON", "SUCCESS", "MISSISSIPPI", "COMMITTEE", "PEPPER"])
    v = math.factorial(len(w))
    for ch in set(w): v //= math.factorial(w.count(ch))
    return Q(c, f"The number of distinct arrangements of the letters of the word {w} is", v, "", "medium", "Divide n! by the factorial of each repeated letter's count.")
@T(C)
def _(c):
    a, b = pick([(6, 4), (7, 5), (8, 6), (5, 3), (9, 7), (10, 8)])
    return Q(c, f"The value of {a}!/{b}! is", math.factorial(a)//math.factorial(b), "", "easy", f"{a}!/{b}! = {'x'.join(str(i) for i in range(a, b, -1))}.")
@T(C)
def _(c):
    n = pick([4, 5, 6, 7, 8])
    return Q(c, f"The number of ways to seat {n} people around a circular table is", math.factorial(n-1), "", "easy", "Circular arrangements of n objects: (n - 1)!.")
@T(C)
def _(c):
    n = pick([6, 8, 10, 12, 15])
    return Q(c, f"In a group of {n} people everyone shakes hands once with everyone else. The total number of handshakes is", math.comb(n, 2), "", "easy", "Choose 2 people from n: nC2.")
@T(C)
def _(c):
    m, w, r, s = pick([5, 6, 7]), pick([4, 5]), pick([2, 3]), pick([1, 2])
    return Q(c, f"A committee has {r} men and {s} women chosen from {m} men and {w} women. The number of ways is", math.comb(m, r)*math.comb(w, s), "", "medium", "Multiply the two independent selections.")

C = "Binomial Theorem"
@T(C)
def _(c):
    n = pick([5, 8, 10, 12, 15, 20])
    return Q(c, f"The number of terms in the expansion of (a + b)^{n} is", n+1, "", "easy", "There are n + 1 terms.")
@T(C)
def _(c):
    n = pick([4, 5, 6, 7, 8, 10])
    return Q(c, f"The sum of the coefficients in the expansion of (1 + x)^{n} is", 2**n, "", "easy", "Put x = 1.")
@T(C)
def _(c):
    n, r = pick([(5, 2), (6, 2), (6, 3), (7, 3), (8, 2), (8, 4), (10, 3)])
    return Q(c, f"The coefficient of x^{r} in the expansion of (1 + x)^{n} is", math.comb(n, r), "", "easy", f"It is {n}C{r}.")
@T(C)
def _(c):
    n, k = pick([4, 5, 6]), pick([2, 3])
    return Q(c, f"The coefficient of x^2 in the expansion of (1 + {k}x)^{n} is", math.comb(n, 2)*k*k, "", "medium", f"{n}C2 x {k}^2.")
@T(C)
def _(c):
    n = pick([4, 6, 8, 10, 12])
    return Q(c, f"In the expansion of (x + y)^{n}, the middle term is the term number", n//2 + 1, "", "easy", "For even n there are n + 1 terms, so the middle one is the (n/2 + 1)th.")
@T(C)
def _(c):
    n = pick([5, 6, 7, 8])
    return Q(c, f"The coefficient of the 4th term in the expansion of (x + y)^{n} is", math.comb(n, 3), "", "easy", "T(r+1) = nCr x^(n-r) y^r, so the 4th term has r = 3.")

C = "Limits Continuity and Differentiability"
@T(C)
def _(c):
    a = pick([1, 2, 3, 4, 5])
    return Q(c, f"lim as x tends to {a} of (x^2 - {a*a})/(x - {a}) is", 2*a, "", "easy", "Factorise: (x - a)(x + a)/(x - a) = x + a.")
@T(C)
def _(c):
    k = pick([2, 3, 4, 5, 7])
    return Q(c, f"lim as x tends to 0 of sin({k}x)/x is", k, "", "easy", "lim sin(x)/x = 1, so the limit is k.")
@T(C)
def _(c):
    k = pick([2, 3, 4, 5])
    return Q(c, f"lim as x tends to 0 of (e^({k}x) - 1)/x is", k, "", "medium", "lim (e^x - 1)/x = 1.")
@T(C)
def _(c):
    a, b = pick([2, 3, 4, 6]), pick([1, 2, 3])
    return Q(c, f"lim as x tends to infinity of ({a}x + 5)/({b}x + 7) is", F(a, b), "", "easy", "Divide the numerator and denominator by x.")
@T(C)
def _(c):
    k, m = pick([2, 3, 4, 6]), pick([1, 2, 3])
    return Q(c, f"lim as x tends to 0 of tan({k}x)/({m}x) is", F(k, m), "", "medium", "lim tan(x)/x = 1.")
@T(C)
def _(c):
    n, a = pick([2, 3, 4]), pick([1, 2, 3])
    return Q(c, f"The derivative of x^{n} at x = {a} is", n*a**(n-1), "", "easy", f"d/dx(x^{n}) = {n}x^{n-1}.")

C = "Application of Derivatives"
@T(C)
def _(c):
    a, p = pick([1, 2, 3, 4]), pick([-2, -1, 1, 2, 3, 5])
    return Q(c, f"The slope of the tangent to y = x^2 {'+' if p > 0 else '-'} {abs(p)}x at x = {a} is", 2*a + p, "", "easy", "Slope = dy/dx = 2x + p.")
@T(C)
def _(c):
    a, x0, k = pick([1, 2]), pick([1, 2, 3]), pick([1, 2, 3, 5])
    return Q(c, f"The minimum value of y = {'' if a == 1 else a}x^2 - {2*a*x0}x + {a*x0*x0 + k} is", k, "", "medium", f"The minimum is at x = {x0}.")
@T(C)
def _(c):
    n, t = pick([2, 3, 4]), pick([1, 2, 3])
    return Q(c, f"A particle moves with displacement s = t^{n} metres. Its velocity at t = {t} s is", n*t**(n-1), "m/s", "easy", "v = ds/dt.")
@T(C)
def _(c):
    r = pick([1, 2, 3, 5, 10])
    return S(c, f"The rate of change of the area of a circle with respect to its radius at r = {r} is", f"{2*r} pi", [f"{r} pi", f"{r*r} pi", f"{4*r} pi", f"{2*r+2} pi"], "medium", "A = pi r^2, so dA/dr = 2 pi r.")
@T(C)
def _(c):
    a = pick([1, 2, 3, 4, 5])
    return Q(c, f"The rate of change of the volume of a cube with respect to its side at a = {a} is", 3*a*a, "", "easy", "V = a^3, so dV/da = 3a^2.")
@T(C)
def _(c):
    p = pick([1, 2, 3, 4, 5])
    return Q(c, f"The maximum value of y = -x^2 + {2*p}x is", p*p, "", "medium", f"The maximum is at x = {p}.")

C = "Integral Calculus"
@T(C)
def _(c):
    a, n = pick([1, 2, 3]), pick([1, 2, 3])
    return Q(c, f"The value of the integral of x^{n} from 0 to {a} is", F(a**(n+1), n+1), "", "easy", f"= a^(n+1)/(n+1) = {a**(n+1)}/{n+1}.")
@T(C)
def _(c):
    p, q, (lo, hi) = pick([2, 4]), pick([1, 3]), pick([(0, 1), (0, 2), (1, 2)])
    return Q(c, f"The value of the integral of ({p}x + {q}) from {lo} to {hi} is", F(p, 2)*(hi*hi - lo*lo) + q*(hi - lo), "", "medium", "Integrate term by term.")
@T(C)
def _(c):
    k, a = pick([2, 4, 6]), pick([1, 2, 3])
    return Q(c, f"The area under y = {k}x from x = 0 to x = {a} is", F(k*a*a, 2), "", "easy", "Area = integral of kx dx = k a^2/2.")
@T(C)
def _(c):
    a = pick([1, 2, 3, 4, 5, 6])
    return Q(c, f"The area under y = x^2 from x = 0 to x = {a} is", F(a**3, 3), "", "easy", "Area = a^3/3.")
@T(C)
def _(c):
    n = pick([2, 3, 4, 5, 6])
    return S(c, f"The integral of x^{n} dx is", f"x^{n+1}/{n+1} + C", [f"x^{n-1}/{n-1} + C", f"{n}x^{n-1} + C", f"x^{n+1} + C", f"x^{n+1}/{n} + C"], "easy", "Increase the power by 1 and divide by the new power.")

C = "Differential Equations"
DE = [("dy/dx = 5", 1, 1), ("d2y/dx2 + y = 0", 2, 1), ("(d3y/dx3)^2 + (dy/dx)^4 = 0", 3, 2), ("d2y/dx2 + (dy/dx)^3 = x", 2, 1), ("(dy/dx)^2 + y = 0", 1, 2), ("d3y/dx3 + x d2y/dx2 = 0", 3, 1), ("y = x dy/dx + (dy/dx)^2", 1, 2), ("d2y/dx2 = sin x", 2, 1)]
for _e, _o, _d in DE:
    TEMPLATES.setdefault(C, []).append(lambda e=_e, v=_o, C=C: S(C, f"The order of the differential equation {e} is", v, [1, 2, 3, 4], "easy", "Order = the highest derivative present."))
    TEMPLATES[C].append(lambda e=_e, v=_d, C=C: S(C, f"The degree of the differential equation {e} is", v, [1, 2, 3, 4], "easy", "Degree = the power of the highest-order derivative."))
@T(C)
def _(c):
    k = pick([2, 3, 4, 5])
    return S(c, f"The general solution of dy/dx = {k}y is", f"y = A e^({k}x)", [f"y = A e^x + {k}", f"y = {k}x + A", f"y = A e^(x/{k})", f"y = {k}A x"], "medium", "Separate the variables and integrate: ln y = kx + C.")
@T(C)
def _(c):
    m, k = pick([1, 2, 3]), pick([1, 2, 3, 4])
    return S(c, f"The general solution of dy/dx = {k*(m+1)}x^{m} is", f"y = {k}x^{m+1} + C", [f"y = {k*(m+1)}x^{m+1} + C", f"y = {k}x^{m} + C", f"y = {k*(m+1)}x^{m-1} + C", f"y = x^{m+1} + C"], "medium", "Integrate both sides with respect to x.")
for _p, _i in [("2/x", "x^2"), ("1/x", "x"), ("tan x", "sec x"), ("3", "e^(3x)"), ("2", "e^(2x)")]:
    TEMPLATES[C].append(lambda p=_p, i=_i, C=C: S(C, f"The integrating factor of dy/dx + ({p})y = Q(x) is", i, ["x^2", "x", "sec x", "e^(3x)", "e^(2x)", "1/x"], "medium", "IF = e to the power of the integral of P dx."))

C = "Straight Lines"
@T(C)
def _(c):
    x1, y1, x2, y2 = [pick(list(range(-3, 6))) for _k in range(4)]
    if x1 == x2: x2 += 1
    return Q(c, f"The slope of the line through ({x1}, {y1}) and ({x2}, {y2}) is", F(y2-y1, x2-x1), "", "easy", "m = (y2 - y1)/(x2 - x1).")
@T(C)
def _(c):
    a, b, h = pick(TR); x1, y1 = pick([0, 1, 2, -1]), pick([0, 1, 3, -2]); s, t = pick([1, -1]), pick([1, -1])
    return Q(c, f"The distance between the points ({x1}, {y1}) and ({x1+s*a}, {y1+t*b}) is", h, "", "easy", "d = sqrt(dx^2 + dy^2).")
@T(C)
def _(c):
    a, b, h = pick(TR[:4]); k, s = pick([1, 2, 3]), pick([1, -1])
    return Q(c, f"The distance of the origin from the line {a}x + {b}y {'+' if s > 0 else '-'} {k*h} = 0 is", k, "", "medium", f"d = |c|/sqrt(a^2 + b^2) = {k*h}/{h}.")
@T(C)
def _(c):
    a, b, k = pick([2, 3, 4, 5]), pick([2, 3, 6]), pick([6, 12, 10, 8])
    return Q(c, f"The x-intercept of the line {a}x + {b}y = {k} is", F(k, a), "", "easy", "Put y = 0.")
@T(C)
def _(c):
    x1, y1, x2, y2 = [pick([0, 2, 4, 6, -2, -4]) for _k in range(4)]
    return S(c, f"The midpoint of the points ({x1}, {y1}) and ({x2}, {y2}) is", f"({(x1+x2)//2}, {(y1+y2)//2})", [f"({(x1+x2)//2 + 1}, {(y1+y2)//2})", f"({(x1+x2)//2}, {(y1+y2)//2 + 1})", f"({x1+x2}, {y1+y2})", f"({(x1-x2)//2}, {(y1-y2)//2})"], "easy", "Midpoint = average of the coordinates.")
@T(C)
def _(c):
    m = pick([2, 3, 4, 5, F(1, 2), F(2, 3)])
    return Q(c, f"A line has slope {N(m)}. The slope of a line perpendicular to it is", -1/F(m), "", "easy", "For perpendicular lines m1 x m2 = -1.")
@T(C)
def _(c):
    a, b = pick([2, 3, 4, 6]), pick([3, 4, 5, 8])
    return Q(c, f"The area of the triangle with vertices (0, 0), ({a}, 0) and (0, {b}) is", F(a*b, 2), "", "easy", "Area = (1/2) x base x height.")

C = "Circles"
@T(C)
def _(c):
    r = pick([3, 4, 5, 6, 7, 8])
    return Q(c, f"The radius of the circle x^2 + y^2 = {r*r} is", r, "", "easy", "x^2 + y^2 = r^2.")
@T(C)
def _(c):
    g, f, k, r = pick([(3, 4, 0, 5), (1, 2, -4, 3), (2, 3, -12, 5), (3, 0, -7, 4), (0, 2, -5, 3), (6, 8, 0, 10), (5, 12, 0, 13)])
    return Q(c, f"The radius of the circle x^2 + y^2 + {2*g}x + {2*f}y + ({k}) = 0 is", r, "", "medium", "r = sqrt(g^2 + f^2 - c).")
@T(C)
def _(c):
    g, f = pick([1, 2, 3, 4, 5]), pick([1, 2, 3, 4])
    return S(c, f"The centre of the circle x^2 + y^2 + {2*g}x + {2*f}y - 4 = 0 is", f"({-g}, {-f})", [f"({g}, {f})", f"({g}, {-f})", f"({-g}, {f})", f"({2*g}, {2*f})"], "easy", "The centre is (-g, -f).")
@T(C)
def _(c):
    r = pick([3, 4, 5, 7, 10])
    if pick([0, 1]): return S(c, f"The circumference of a circle of radius {r} is", f"{2*r} pi", [f"{r} pi", f"{r*r} pi", f"{4*r} pi", f"{2*r+1} pi"], "easy", "C = 2 pi r.")
    return S(c, f"The area of a circle of radius {r} is", f"{r*r} pi", [f"{2*r} pi", f"{r} pi", f"{r*r*2} pi", f"{r*r+1} pi"], "easy", "A = pi r^2.")
@T(C)
def _(c):
    r, (x, y) = pick([5, 13, 10]), pick([(3, 4), (1, 1), (6, 8), (5, 12), (0, 0), (2, 2), (10, 0), (12, 5)])
    v = "on the circle" if x*x + y*y == r*r else "inside the circle" if x*x + y*y < r*r else "outside the circle"
    return S(c, f"The point ({x}, {y}) lies ___ the circle x^2 + y^2 = {r*r}.", v, ["on the circle", "inside the circle", "outside the circle", "at the centre of every circle"], "medium", "Compare x^2 + y^2 with r^2.")
@T(C)
def _(c):
    x, y, r, t = pick([(5, 12, 5, 12), (13, 0, 5, 12), (10, 0, 6, 8), (5, 0, 3, 4), (8, 6, 6, 8)])
    return Q(c, f"The length of the tangent from the point ({x}, {y}) to the circle x^2 + y^2 = {r*r} is", t, "", "medium", "Length = sqrt(x1^2 + y1^2 - r^2).")

C = "Conic Sections"
@T(C)
def _(c):
    a = pick([1, 2, 3, 4, 5])
    return S(c, f"The focus of the parabola y^2 = {4*a}x is", f"({a}, 0)", [f"({2*a}, 0)", f"(0, {a})", f"({4*a}, 0)", f"(-{a}, 0)"], "easy", "For y^2 = 4ax the focus is (a, 0).")
@T(C)
def _(c):
    a = pick([1, 2, 3, 4, 5])
    return Q(c, f"The length of the latus rectum of the parabola y^2 = {4*a}x is", 4*a, "", "easy", "Latus rectum = 4a.")
@T(C)
def _(c):
    a, b, h = pick([(5, 3, 4), (13, 5, 12), (5, 4, 3), (10, 6, 8), (17, 8, 15), (25, 7, 24)])
    return Q(c, f"The eccentricity of the ellipse x^2/{a*a} + y^2/{b*b} = 1 is", F(h, a), "", "medium", f"e = sqrt(1 - b^2/a^2) = {h}/{a}.")
@T(C)
def _(c):
    a, b, h = pick([(3, 4, 5), (5, 12, 13), (4, 3, 5), (8, 15, 17), (12, 5, 13)])
    return Q(c, f"The eccentricity of the hyperbola x^2/{a*a} - y^2/{b*b} = 1 is", F(h, a), "", "medium", f"e = sqrt(1 + b^2/a^2) = {h}/{a}.")
@T(C)
def _(c):
    a, b = pick([(5, 3), (5, 4), (13, 5), (10, 6)])
    return Q(c, f"The length of the latus rectum of the ellipse x^2/{a*a} + y^2/{b*b} = 1 is", F(2*b*b, a), "", "medium", "Latus rectum = 2b^2/a.")
@T(C)
def _(c):
    a, b, h = pick([(5, 3, 4), (13, 5, 12), (5, 4, 3), (10, 6, 8)])
    return S(c, f"The foci of the ellipse x^2/{a*a} + y^2/{b*b} = 1 are at", f"(±{h}, 0)", [f"(±{a}, 0)", f"(0, ±{h})", f"(±{b}, 0)", f"(±{a+b}, 0)"], "medium", "Foci are at (±ae, 0), where ae = sqrt(a^2 - b^2).")

C = "Three Dimensional Geometry"
@T(C)
def _(c):
    x, y, z, d = pick(TD)
    return Q(c, f"The distance of the point ({x}, {y}, {z}) from the origin is", d, "", "easy", "d = sqrt(x^2 + y^2 + z^2).")
@T(C)
def _(c):
    x1, y1, z1, x2, y2, z2 = [pick([0, 1, 2, 3, 4]) for _k in range(6)]
    return S(c, f"The direction ratios of the line joining ({x1}, {y1}, {z1}) and ({x2}, {y2}, {z2}) are", f"{x2-x1}, {y2-y1}, {z2-z1}", [f"{x1-x2}, {y2-y1}, {z2-z1}", f"{x2+x1}, {y2+y1}, {z2+z1}", f"{x2-x1}, {y1-y2}, {z2-z1}", f"{x2-x1+1}, {y2-y1}, {z2-z1}"], "easy", "Subtract the coordinates.")
@T(C)
def _(c):
    x, y, z, d = pick(TD)
    return S(c, f"The direction cosines of the vector with direction ratios ({x}, {y}, {z}) are", f"{x}/{d}, {y}/{d}, {z}/{d}", [f"{x}, {y}, {z}", f"{x}/{d+1}, {y}/{d+1}, {z}/{d+1}", f"{x*x}/{d}, {y*y}/{d}, {z*z}/{d}", f"1/{d}, 1/{d}, 1/{d}"], "medium", "Divide each ratio by the magnitude.")
@T(C)
def _(c):
    l, m, n = pick([(1, 2, 2), (2, 3, 6), (4, 4, 7), (1, 4, 8)]); d = {(1, 2, 2): 3, (2, 3, 6): 7, (4, 4, 7): 9, (1, 4, 8): 9}[(l, m, n)]
    return S(c, f"If two direction cosines of a line are {l}/{d} and {m}/{d}, the third (positive) is", f"{n}/{d}", [f"{n+1}/{d}", f"{n-1}/{d}", f"{l+m}/{d}", f"1/{d}"], "medium", "l^2 + m^2 + n^2 = 1.")
@T(C)
def _(c):
    x1, y1, z1, x2, y2, z2 = [pick([0, 2, 4, 6, -2]) for _k in range(6)]
    return S(c, f"The midpoint of ({x1}, {y1}, {z1}) and ({x2}, {y2}, {z2}) is", f"({(x1+x2)//2}, {(y1+y2)//2}, {(z1+z2)//2})", [f"({x1+x2}, {y1+y2}, {z1+z2})", f"({(x1+x2)//2 + 1}, {(y1+y2)//2}, {(z1+z2)//2})", f"({(x1-x2)//2}, {(y1-y2)//2}, {(z1-z2)//2})", f"({(x1+x2)//2}, {(y1+y2)//2 + 1}, {(z1+z2)//2})"], "easy", "Average the coordinates.")
@T(C)
def _(c):
    a, b, z, d = pick(TD); k = pick([1, 2, 3])
    return Q(c, f"The distance of the plane {a}x + {b}y + {z}z = {k*d} from the origin is", k, "", "medium", "d = |D|/sqrt(a^2 + b^2 + c^2).")

C = "Vector Algebra"
@T(C)
def _(c):
    x, y, z, d = pick(TD)
    return Q(c, f"The magnitude of the vector {x}i + {y}j + {z}k is", d, "", "easy", "|v| = sqrt(x^2 + y^2 + z^2).")
@T(C)
def _(c):
    a, b = [[pick([-2, -1, 1, 2, 3, 4]) for _k in range(3)] for _j in range(2)]
    return Q(c, f"The dot product of {a[0]}i + {a[1]}j + {a[2]}k and {b[0]}i + {b[1]}j + {b[2]}k is", sum(x*y for x, y in zip(a, b)), "", "easy", "Multiply matching components and add.")
@T(C)
def _(c):
    a2, a3, b2, b3 = pick([1, 2, 3]), pick([1, 2, 3]), pick([1, 2, -1]), pick([1, -1, -2])
    return Q(c, f"The vectors i + {a2}j + {a3}k and ki + {b2}j + {b3}k are perpendicular. The value of k is", -(a2*b2 + a3*b3), "", "medium", "Perpendicular vectors have dot product 0: k + a2 b2 + a3 b3 = 0.", wrongs=[a2*b2 + a3*b3, a2*b2 + a3*b3 + 1, -(a2*b2 + a3*b3) + 2, 0])
for _t, _r in [("i x j", "k"), ("j x k", "i"), ("k x i", "j"), ("j x i", "-k"), ("k x j", "-i"), ("i x k", "-j")]:
    TEMPLATES[C].append(lambda t=_t, r=_r, C=C: S(C, f"The value of {t} is", r, ["i", "j", "k", "-i", "-j", "-k", "0"], "easy", "Use the cyclic order i, j, k: reversing the order changes the sign."))
@T(C)
def _(c):
    b = pick([(1, 2, 2, 3), (2, 3, 6, 7), (2, 6, 9, 11)])
    while True:
        a = [pick([0, 1, 2, 3, 7, 11, 14, 22]) for _k in range(3)]
        dot = a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
        if dot % b[3] == 0: break
    return Q(c, f"The projection of {a[0]}i + {a[1]}j + {a[2]}k on {b[0]}i + {b[1]}j + {b[2]}k is", dot//b[3], "", "medium", "Projection = (a . b)/|b|.")
@T(C)
def _(c):
    a, b = [[pick([-2, -1, 1, 2, 3, 4]) for _k in range(3)] for _j in range(2)]
    return S(c, f"The sum of {a[0]}i + {a[1]}j + {a[2]}k and {b[0]}i + {b[1]}j + {b[2]}k is", f"{a[0]+b[0]}i + {a[1]+b[1]}j + {a[2]+b[2]}k", [f"{a[0]-b[0]}i + {a[1]-b[1]}j + {a[2]-b[2]}k", f"{a[0]+b[0]}i + {a[1]-b[1]}j + {a[2]+b[2]}k", f"{a[0]*b[0]}i + {a[1]*b[1]}j + {a[2]*b[2]}k", f"{a[0]+b[0]+1}i + {a[1]+b[1]}j + {a[2]+b[2]}k"], "easy", "Add the matching components.")

C = "Trigonometry"
TV = [("sin 30°", "1/2"), ("cos 60°", "1/2"), ("tan 45°", "1"), ("sin 90°", "1"), ("cos 0°", "1"), ("sin 45°", "1/sqrt(2)"), ("cos 30°", "sqrt(3)/2"), ("tan 60°", "sqrt(3)"), ("tan 30°", "1/sqrt(3)"), ("sin 60°", "sqrt(3)/2"), ("cos 90°", "0"), ("sec 60°", "2"), ("cosec 30°", "2")]
for _a, _b in TV:
    TEMPLATES.setdefault(C, []).append(lambda a=_a, b=_b, C=C: S(C, f"The value of {a} is", b, [x for _, x in TV] + ["-1"], "easy", "Use the standard values table."))
@T(C)
def _(c):
    o, a, h = pick(TR); w = pick(["cos", "tan", "cosec"])
    r = {"cos": F(a, h), "tan": F(o, a), "cosec": F(h, o)}[w]
    return Q(c, f"If sin(x) = {o}/{h} and x is acute, then {w}(x) is", r, "", "medium", f"The sides of the right triangle are {o}, {a}, {h}.", wrongs=[F(o, h), F(a, o), F(h, a), F(o, a) + 1, F(a, h) + F(1, 5)])
@T(C)
def _(c):
    o, a, h = pick(TR)
    return Q(c, f"If sin(x) = {o}/{h} and x is acute, then sin(2x) is", F(2*o*a, h*h), "", "medium", "sin 2x = 2 sin x cos x.")
for _q, _r in [("sin(90° - x)", "cos x"), ("sin(180° - x)", "sin x"), ("cos(-x)", "cos x"), ("tan(180° + x)", "tan x"), ("sin(-x)", "-sin x"), ("cos(90° - x)", "sin x")]:
    TEMPLATES[C].append(lambda q=_q, r=_r, C=C: S(C, f"{q} is equal to", r, ["sin x", "cos x", "-sin x", "-cos x", "tan x"], "easy", "Use the standard angle identities."))
@T(C)
def _(c):
    d, (ang, f) = pick([10, 20, 30, 40, 50, 60]), pick([(45, "{d}"), (60, "{d} sqrt(3)"), (30, "{d}/sqrt(3)")])
    return S(c, f"From a point {d} m from the foot of a tower, the angle of elevation of its top is {ang} degrees. The height of the tower is", f.format(d=d) + " m", [x.format(d=d) + " m" for x in ("{d}", "{d} sqrt(3)", "{d}/sqrt(3)", "{d}/2")], "medium", "height = distance x tan(angle).")
@T(C)
def _(c):
    s, r = pick([("pi/6", 30), ("pi/4", 45), ("pi/3", 60), ("pi/2", 90), ("2pi/3", 120), ("3pi/4", 135), ("5pi/6", 150)])
    return S(c, f"{s} radians is equal to", f"{r} degrees", [f"{x} degrees" for x in (30, 45, 60, 90, 120, 135, 150, 180)], "easy", "pi radians = 180 degrees.")

C = "Statistics"
def _mean_list(n):
    m = pick(list(range(5, 21)))
    while True:
        xs = [pick(list(range(1, 31))) for _k in range(n-1)]; last = n*m - sum(xs)
        if 1 <= last <= 30: return xs + [last], m
@T(C)
def _(c):
    xs, m = _mean_list(pick([4, 5]))
    return Q(c, f"The mean of {', '.join(map(str, xs))} is", m, "", "easy", "Mean = sum / number of observations.")
@T(C)
def _(c):
    xs = R.sample(range(1, 40), pick([5, 7]))
    return Q(c, f"The median of {', '.join(map(str, xs))} is", sorted(xs)[len(xs)//2], "", "easy", "Arrange in order and take the middle value.", wrongs=[sorted(xs)[len(xs)//2 - 1], sorted(xs)[len(xs)//2 + 1], sum(xs)//len(xs), max(xs), min(xs)])
@T(C)
def _(c):
    xs = R.sample(range(1, 30), 5); m = pick(xs); data = xs + [m, m]; R.shuffle(data)
    return Q(c, f"The mode of {', '.join(map(str, data))} is", m, "", "easy", "The mode is the most frequent value.", wrongs=[x for x in xs if x != m])
@T(C)
def _(c):
    xs = R.sample(range(1, 50), 6)
    return Q(c, f"The range of {', '.join(map(str, xs))} is", max(xs)-min(xs), "", "easy", "Range = maximum - minimum.")
@T(C)
def _(c):
    n = pick([3, 5, 7, 9, 11])
    return Q(c, f"The variance of the first {n} natural numbers is", F(n*n - 1, 12), "", "medium", "Variance = (n^2 - 1)/12.")
@T(C)
def _(c):
    while True:
        xs = [pick(list(range(1, 12))) for _k in range(pick([3, 4]))]
        if sum(xs) % len(xs) == 0: break
    m = F(sum(xs), len(xs))
    return Q(c, f"The variance of the data {', '.join(map(str, xs))} is", sum((x-m)**2 for x in xs)/len(xs), "", "medium", "Variance = mean of the squared deviations from the mean.")

C = "Mathematical Reasoning"
FM = {"p and q": lambda p, q: p and q, "p or q": lambda p, q: p or q, "p implies q": lambda p, q: (not p) or q, "q implies p": lambda p, q: (not q) or p, "p if and only if q": lambda p, q: p == q, "(not p) and q": lambda p, q: (not p) and q, "p and (not q)": lambda p, q: p and not q, "not p": lambda p, q: not p}
@T(C)
def _(c):
    p, q, want = pick([True, False]), pick([True, False]), pick([True, False])
    good = [k for k, f in FM.items() if f(p, q) == want]; bad = [k for k, f in FM.items() if f(p, q) != want]
    if len(good) < 1 or len(bad) < 3: return None
    return S(c, f"p is {'true' if p else 'false'} and q is {'true' if q else 'false'}. Which statement is {'TRUE' if want else 'FALSE'}?", pick(good), bad, "medium", "Evaluate each compound statement with the given truth values.")
FACTS[C] = [
    "The negation of 'All birds can fly' is|Some bird cannot fly|No bird can fly|All birds cannot fly|Some birds can fly|The negation of 'all' is 'some ... not'.",
    "The negation of 'p or q' is|(not p) and (not q)|(not p) or (not q)|p and q|p or (not q)|De Morgan's law.",
    "The negation of 'p and q' is|(not p) or (not q)|(not p) and (not q)|p or q|p and (not q)|De Morgan's law.",
    "The contrapositive of 'p implies q' is|(not q) implies (not p)|q implies p|(not p) implies (not q)|p implies (not q)|It is logically equivalent to the original.",
    "The converse of 'p implies q' is|q implies p|(not p) implies (not q)|(not q) implies (not p)|p and q|Swap the hypothesis and conclusion.",
    "The statement 'p or (not p)' is a|Tautology|Contradiction|Contingency|Converse|It is always true.",
    "The statement 'p and (not p)' is a|Contradiction|Tautology|Contingency|Converse|It is always false.",
    "Which of these is NOT a statement?|Close the door|7 is a prime number|2 + 2 = 5|The sun rises in the east|A statement must be either true or false.",
    "The negation of 'x is even' is|x is odd|x is a prime|x is positive|x is zero|For an integer x, not even means odd."]
