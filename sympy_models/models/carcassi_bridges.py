"""Carcassi's results tied to the rest of the library.

models/carcassi.py checks the computations of the notes. This module registers what connects them to the graph:

  * nine equations of kb_carcassi.py (the other two are checked in the quantum models), each substituted with a worked case of models/carcassi.py;
  * three joins of the graph between Carcassi's equations and other library equations;
  * a bridge to the tilings: the hat's substitution is unimodular (determinant -1) but inflates area by phi^4, so by
    the entropy law of [GCI] a distribution over a tile gains ln(phi^4) nats per inflation step;
  * two checks tying references of the tiny edition (Banks, Eroshenko) to library equations.

Not tested: the arguments of the works cited; the correspondence with the tilings is between two formulas and is not
a theorem about tilings or phase space. Quoted and not derived: the hat's characteristic polynomial, the Spectre's
and Chair44's inflation factors (from the tilings models).
"""
import sympy as sp

import knowledgebase as kb
from eqlib import Equation, check, register

NAME = "carcassi_bridges"
ENTRY = "carcassi"

# registered key -> knowledge-base equations it cross-checks (read by models/knowledge.py)
BRIDGES: dict[str, list[str]] = {}


def _eq(key, title, source, latex, notes, cites, kind="paper"):
    return register(NAME, Equation(key=key, entry=ENTRY, title=title, source_kind=kind, source=source,
                                   latex_str=latex, notes=notes, cites=list(cites)))


def holds(name, **values):
    """Does the knowledge-base equation `name` hold for symbol values given as sympy expressions?"""
    rel = kb.equation(name).relation()
    sub = {sp.Symbol(k): v for k, v in values.items()}
    return sp.simplify(sp.expand_log(sp.expand((rel.lhs - rel.rhs).subs(sub)), force=True)) == 0


_holds = holds


def build_and_verify():
    _knowledge_base_readings()
    _knowledge_base_joins()
    _bridge_to_tilings()
    _related_work()


def _knowledge_base_readings():
    """Nine knowledge-base equations of kb_carcassi.py, each checked against the computation it quotes."""
    sigma, a, m, k, hbar, w, p, v = sp.symbols("sigma a m k hbar w p v", positive=True)
    e = register(NAME, Equation(
        key="kb_carcassi_equations", entry=ENTRY, title="Carcassi's equations in the knowledge base",
        source_kind="knowledge-base", source="kb_carcassi.py: nine equations with readings, checked here at concrete cases",
        latex_str=(r"\rho_x=\rho_yJ,\quad I_x=I_y-\ln J,\quad u=\frac{\hbar k}{m},\quad muL=2\pi n\hbar,\quad "
                   r"E=Q+\tfrac12mu^2+V,%%BR%%H=H_b-wp,\quad H_s=H/a,\quad s_x^2+s_y^2+s_z^2=1,\quad Ka=G-Bv"),
        notes="Each equation of kb_carcassi.py is substituted with the values of one worked case from the model above: a "
              "Gaussian under y = a x, a plane wave, a boost of a free particle, the sphere of spin states, and the "
              "Lagrangian (1/2) m v^2 - U(q), for which the Euler-Lagrange equation is Newton's. This checks the readings "
              "against the computation, not the book's statements.", cites=["carcassi-information", "carcassi-fluid", "carcassi-field"]))
    gauss = lambda s_: sp.log(2 * sp.pi * sp.E * s_**2) / 2
    check(NAME, "'Density under change of variables' for a Gaussian under y = a x (J = a)",
          _holds("Density under change of variables", rho_x=sp.exp(-sp.Symbol("x") ** 2 / (2 * sigma**2)) / (sigma * sp.sqrt(2 * sp.pi)),
                 rho_y=sp.exp(-sp.Symbol("x") ** 2 / (2 * sigma**2)) / (a * sigma * sp.sqrt(2 * sp.pi)), J=a), eq=e)
    check(NAME, "'Entropy under change of variables' for the same Gaussians",
          _holds("Entropy under change of variables", I_x=gauss(sigma), I_y=gauss(a * sigma), J=a), eq=e)
    check(NAME, "'Madelung velocity' for the plane wave of wave number k", _holds("Madelung velocity", u=hbar * k / m, hbar=hbar, k=k, m=m), eq=e)
    check(NAME, "'Madelung energy' for a plane wave: hbar omega = (1/2) m u^2 with Q = 0, V = 0",
          _holds("Madelung energy", E=hbar**2 * k**2 / (2 * m), Q=0, m=m, u=hbar * k / m, V=0), eq=e)
    check(NAME, "'Madelung circulation' for k = 2 pi n / L",
          _holds("Madelung circulation", m=m, u=hbar * (2 * sp.pi * sp.Symbol("n") / sp.Symbol("L")) / m, L=sp.Symbol("L"),
                 n=sp.Symbol("n"), hbar=hbar), eq=e)
    check(NAME, "'Galilean shift of the Hamiltonian' for H_b = p^2 / 2m", _holds("Galilean shift of the Hamiltonian", H=p**2 / (2 * m) - w * p,
                                                                            H_b=p**2 / (2 * m), w=w, p=p), eq=e)
    check(NAME, "'Time-unit change of the Hamiltonian' for H = p^2 / 2m", _holds("Time-unit change of the Hamiltonian", H_s=p**2 / (2 * m * a),
                                                                            H=p**2 / (2 * m), a=a), eq=e)
    ph, sz = sp.symbols("phi s_z", real=True)
    check(NAME, "'Unit spin vector' for the embedding of the sphere",
          _holds("Unit spin vector", s_x=sp.sqrt(1 - sz**2) * sp.cos(ph), s_y=sp.sqrt(1 - sz**2) * sp.sin(ph), s_z=sz), eq=e)
    # L = m v^2/2 - U(q): K = m, G = -U'(q), B = 0
    Uq = sp.Function("U")(sp.Symbol("q"))
    check(NAME, "'Lagrangian acceleration' for L = m v^2/2 - U(q): K = m, G = -U', B = 0 gives m a = -U'",
          _holds("Lagrangian acceleration", K=m, a=-sp.diff(Uq, sp.Symbol("q")) / m, G=-sp.diff(Uq, sp.Symbol("q")),
                 B=0, v=v), eq=e)
    BRIDGES[e.key] = [x[0] for x in __import__("kb_carcassi").EQUATIONS[:9]]   # the nine substituted above


def _knowledge_base_joins():
    """Joins of the graph between Carcassi's equations and the rest of the library, registered with their algebra."""
    for a, b, pivot in (("Density under change of variables", "Entropy under change of variables", "jacobian determinant"),
                        ("Madelung velocity", "Madelung circulation", "speed"),
                        ("Momentum", "Galilean shift of the Hamiltonian", "momentum")):
        j = kb.join(a, b, pivot)
        check(NAME, f"the library joins '{a}' and '{b}' on {pivot}", j is not None)
        if j is None:
            continue
        eq = register(NAME, kb.join_to_equation(j, ENTRY))
        for passed in j.verify():
            check(NAME, passed, True, eq=eq)


# --------------------------------------------------------------------------------------------------
def _bridge_to_tilings():
    phi = (1 + sp.sqrt(5)) / 2
    x = sp.symbols("x")
    hat_poly = sp.expand((x**2 - 1) * (x**2 - 7 * x + 1))      # characteristic polynomial of the four-metatile substitution
    det_M = hat_poly.subs(x, 0)                                 # monic of degree 4: det M = constant term
    area = sp.simplify(sp.expand(phi**4))
    spectre = 4 + sp.sqrt(15)
    chair_volume = 2**3
    e = _eq("gcb_inflation_entropy", "The entropy cost of an inflation step",
            "derived: the entropy law of [GCI] applied to the area (volume) factors of the tilings models",
            r"I_{n+1}=I_n+\ln\lambda,\ \ \lambda=\varphi^4\ (\text{hat}),\ \ 4+\sqrt{15}\ (\text{Spectre}),\ \ 8\ (\text{Chair44});%%BR%%"
            r"\det M_{\text{hat}}=-1,\ \ \ln\varphi^4=4\ln\varphi\approx1.925\ \text{nats}",
            "An inflation step re-measures a tile in units of the next level: a change of variables with the constant "
            "Jacobian lambda, the area (volume) factor. By the law of [GCI] a uniform distribution over one tile gains ln "
            "lambda nats. The hat's substitution matrix, though, is unimodular (determinant -1), so it permutes the tile "
            "counts exactly while the geometric inflation does not preserve area. This is a correspondence between two "
            "formulas, not a theorem about tilings or about phase space: a tiling is not a phase space and nothing here "
            "uses a symplectic form. The characteristic polynomial and the inflation factors are quoted from the tilings "
            "models.", ["carcassi-information", "hartshorn-romanov"], kind="derived")
    check(NAME, "the hat's characteristic polynomial (x^2-1)(x^2-7x+1) has determinant -1", det_M == -1, eq=e)
    check(NAME, "the hat's area factor phi^4 is a root of x^2 - 7x + 1", sp.simplify(area**2 - 7 * area + 1) == 0, eq=e)
    check(NAME, "ln(phi^4) = 4 ln(phi), about 1.925 nats",
          abs(sp.N(sp.log(area) - 4 * sp.log(phi), 40)) < sp.Float('1e-30') and abs(float(sp.log(area)) - 1.9248) < 1e-3, eq=e)
    check(NAME, "the Spectre's factor 4 + sqrt 15 has norm 1: it is a unit, ln(4 + sqrt 15) = 2.063 nats",
          sp.simplify((4 + sp.sqrt(15)) * (4 - sp.sqrt(15))) == 1 and abs(float(sp.log(spectre)) - 2.0634) < 1e-3, eq=e)
    check(NAME, "Chair44 doubles lengths, so a three-dimensional tile gains ln 8 = 3 ln 2 nats",
          sp.simplify(sp.log(chair_volume) - 3 * sp.log(2)) == 0, eq=e)
    check(NAME, "an inflation step with Jacobian 1 would preserve the entropy: ln 1 = 0", sp.log(1) == 0, eq=e)
    BRIDGES[e.key] = ["Entropy under change of variables"]


# --------------------------------------------------------------------------------------------------
def _related_work():
    """Two checks tying references of the tiny edition to library equations (see the paper, Section 5)."""
    # [Banks] the number of states of a region: Boltzmann entropy joined with Bekenstein-Hawking entropy
    G, hbar, c, A, kB = sp.symbols("G hbar c A k_B", positive=True)
    j = kb.join("Boltzmann entropy", "Bekenstein-Hawking entropy", "entropy")
    check(NAME, "the library joins 'Boltzmann entropy' and 'Bekenstein-Hawking entropy' on entropy", j is not None)
    ell2 = hbar * G / c**3                                         # the library's Planck length, squared
    log_w = c**3 * A / (4 * G * hbar)                              # ln W from k_B ln W = k_B c^3 A / (4 G hbar)
    import scipy.constants as sc
    numeric = log_w.subs({G: sc.G, hbar: sc.hbar, c: sc.c, A: 1.0})
    e = _eq("gcr_state_count", "The number of states of a region",
            "derived: the library's Boltzmann entropy joined with its Bekenstein-Hawking entropy",
            r"S=k_B\ln W,\ S=\frac{k_Bc^3A}{4G\hbar}\ \Longrightarrow\ \ln W=\frac{c^3A}{4G\hbar}=\frac{A}{4\ell_P^2}"
            r"\approx10^{69}\ \text{for}\ A=1\,\mathrm{m}^2",
            "The graph gives the logarithm of the number of microstates of a region bounded by an area A as A over four "
            "Planck areas; about 10^69 per square metre. The argument of the paper cited, that a finite detector has "
            "exponentially fewer accessible states than the region it probes, is about this number; it is not tested here, "
            "and neither is the claim about type II_1 algebras. The count is the library's semiclassical formula, "
            "taken as quoted.", ["banks-observers"], kind="derived")
    check(NAME, "ln W = c^3 A / (4 G hbar) equals A / (4 l_P^2) with the library's Planck length l_P^2 = hbar G / c^3",
          sp.simplify(log_w - A / (4 * ell2)) == 0, eq=e)
    check(NAME, "ln W is about 9.6e68 for one square metre, in SI units", 9.5e68 < float(numeric) < 9.7e68, eq=e)
    if j is not None:
        for passed in j.verify():
            check(NAME, passed, True, eq=e)
    BRIDGES[e.key] = ["Boltzmann entropy", "Bekenstein-Hawking entropy"]

    # [Eroshenko] the escape speed at the Schwarzschild radius is the speed of light
    M, r = sp.symbols("M r", positive=True)
    rs = 2 * G * M / c**2
    j2 = kb.join("Schwarzschild radius", "Escape velocity", "gravitational constant")
    check(NAME, "the library joins 'Schwarzschild radius' and 'Escape velocity' on the gravitational constant", j2 is not None)
    e2 = _eq("gcr_horizon_escape", "The escape speed at the horizon",
             "derived: the library's Schwarzschild radius joined with its escape velocity",
             r"r_s=\frac{2GM}{c^2},\ v_e=\sqrt{\frac{2GM}{r}}\ \Longrightarrow\ v_e^2\,r=c^2r_s,\quad v_e(r_s)=c",
             "At the Schwarzschild radius the escape speed of the library's Newtonian formula is the speed of light, so any "
             "layer leaving the horizon from inside must exceed it; the paper cited takes the layer to move faster than "
             "light, which it says needs matter violating the energy conditions. This is a statement about the formulas, "
             "not about the paper's metric, which is not in the graph, and the Newtonian escape velocity is only a "
             "heuristic at a horizon.", ["eroshenko-warp"], kind="derived")
    check(NAME, "v_e(r_s) = c for the library's formulas", sp.simplify(sp.sqrt(2 * G * M / rs) - c) == 0, eq=e2)
    check(NAME, "v_e^2 r = c^2 r_s for every r on the escape-speed curve",
          sp.simplify((2 * G * M / r) * r - c**2 * rs) == 0, eq=e2)
    if j2 is not None:
        for passed in j2.verify():
            check(NAME, passed, True, eq=e2)
    BRIDGES[e2.key] = ["Schwarzschild radius", "Escape velocity"]
