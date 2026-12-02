"""Gabriele Carcassi's results, checked in sympy.

The chapters of the book in this repository (the physics repository) are Carcassi's derivation of classical and
quantum mechanics from physical assumptions and four sets of notes. The derivation is a chain of propositions
about structure (a symplectic form, a unitary evolution) and cannot be checked by a computer algebra system.
The notes contain concrete computations, and those are what is checked here, in the "tiny" edition of each:

  [GCI]  Hamiltonian Mechanics Is Conservation of Information (2017)
  [GCL]  Notes on Understanding the Lagrangian (2017)
  [GCB]  Notes on Galilean and Lorentz Transformations in Phase Space (2017)
  [GCF]  Notes on Field Theory (2015, revised 2020)
  [GCQ]  Fluid Dynamics Quantum Notes (2018)

Verified here:
  * [GCI] Hamilton's equations generate a divergence-free flow; in one degree of freedom the Jacobian of a change of
    variables is the Poisson bracket {Q, P}; the entropy of a Gaussian changes by ln|det J| under a linear map,
    which is the transformation law of the paper; and a canonical (determinant 1) linear map leaves the entropy of
    a Gaussian unchanged.
  * [GCL] The expansion of the Euler-Lagrange equation, with the sign of its last term corrected; the degenerate case
    L = R(q) v + A(v) gives an identically satisfied equation and a path-independent action.
  * [GCB] The two-form of the extended phase space is not preserved by the boosts as the note writes them, and is
    preserved when the energy is read as minus the time component of the covariant momentum, the convention of
    the note's own two-form. The note marks this passage TODO; the check says the sign is where the fix is.
  * [GCQ] The polar form of the Schroedinger equation: its imaginary part is the continuity equation, its real part
    the Madelung energy; quantised circulation.
  * [GCF] The spin-1/2 phase space and its so(3) brackets; the contraction of the energy-momentum tensor with the
    evolution direction, and when the evolution direction is minus the gradient of s.
  * Bridge: the hat's substitution is unimodular (determinant -1) but inflates area by phi^4, so by the law of
    [GCI] a distribution over a tile gains ln(phi^4) nats of entropy per inflation step.

Not tested: any of the propositions of the derivation itself (they are theorems about structure on state spaces),
that the book's statements are correct beyond the computations named above, and the physical reading of any
computation. Three things are quoted and not derived: the hat's characteristic polynomial, the Spectre's and
Chair44's inflation factors (from the tilings models).
"""
import sympy as sp

import knowledgebase as kb
from eqlib import Equation, check, register

NAME = "carcassi"
ENTRY = "carcassi"
GCI = "[GCI] Carcassi and Aidala, Hamiltonian Mechanics Is Conservation of Information"
GCL = "[GCL] Carcassi, Notes on Understanding the Lagrangian"
GCB = "[GCB] Carcassi, Notes on Galilean and Lorentz Transformations in Phase Space"
GCF = "[GCF] Carcassi, Notes on Field Theory"
GCQ = "[GCQ] Carcassi, Fluid Dynamics Quantum Notes"

# registered key -> knowledge-base equations it cross-checks (read by models/knowledge.py)
BRIDGES: dict[str, list[str]] = {}


def _eq(key, title, source, latex, notes, cites, kind="paper"):
    e = register(NAME, Equation(key=key, entry=ENTRY, title=title, source_kind=kind, source=source,
                                latex_str=latex, notes=notes, cites=list(cites)))
    return e


def two_form_pullback(omega, old, new):
    """The matrix of the pullback of the two-form with matrix `omega` in the `new` coordinates, written in the
    `old` ones: J^T omega J with J = d(new)/d(old). A two-form A_{ij} dx^i ^ dx^j is preserved if this equals omega."""
    J = sp.Matrix([[sp.diff(n, o) for o in old] for n in new])
    return sp.simplify(J.T * omega * J)


def build_and_verify():
    _hamiltonian_information()
    _lagrangian()
    _boosts()
    _fluid_and_spin()
    _field_theory()
    _knowledge_base_readings()
    _knowledge_base_joins()
    _bridge_to_tilings()
    _related_work()
    _hartshorn_romanov()


# --------------------------------------------------------------------------------------------------
def _hamiltonian_information():
    q, p, t = sp.symbols("q p t", real=True)
    H = sp.Function("H")(q, p)

    # Hamilton's equations give a divergence-free vector field
    div = sp.diff(sp.diff(H, p), q) + sp.diff(-sp.diff(H, q), p)
    e = _eq("gci_liouville", "Hamilton's flow is divergence free", GCI + ", single degree of freedom",
            r"\dot q=\frac{\partial H}{\partial p},\quad \dot p=-\frac{\partial H}{\partial q}"
            r"\ \Longrightarrow\ \frac{\partial\dot q}{\partial q}+\frac{\partial\dot p}{\partial p}=0",
            "The vector field S = (dq/dt, dp/dt) conserves area and the value of a transported density, because the "
            "mixed second derivatives cancel. Checked for a generic smooth H.", ["carcassi-information"])
    check(NAME, "div S = d_q d_p H - d_p d_q H = 0 for a generic H", sp.simplify(div) == 0, eq=e)

    # in one degree of freedom the Jacobian of (q, p) -> (Q, P) is the Poisson bracket {Q, P}
    Q, P = sp.Function("Q")(q, p), sp.Function("P")(q, p)
    jac = sp.Matrix([[sp.diff(Q, q), sp.diff(Q, p)], [sp.diff(P, q), sp.diff(P, p)]]).det()
    bracket = sp.diff(Q, q) * sp.diff(P, p) - sp.diff(P, q) * sp.diff(Q, p)
    e = _eq("gci_jacobian_bracket", "The Jacobian is the Poisson bracket",
            GCI + ", single degree of freedom",
            r"\left|\frac{\partial(Q,P)}{\partial(q,p)}\right|=\{Q,P\}"
            r"=\frac{\partial Q}{\partial q}\frac{\partial P}{\partial p}-\frac{\partial P}{\partial q}\frac{\partial Q}{\partial p}",
            "So a change of variables preserves the density and its entropy exactly when {Q, P} = 1, that is, when it is "
            "canonical. This is a one-degree-of-freedom statement; for several the paper asks for the same of each "
            "marginal.", ["carcassi-information"])
    check(NAME, "det of the Jacobian of (Q, P) equals Q_q P_p - P_q Q_p for generic Q, P",
          sp.expand(jac - bracket) == 0, eq=e)

    # entropy of a Gaussian under a linear map: the transformation law I_x = I_y - E[ln J]
    sigma, a = sp.symbols("sigma a", positive=True)
    x = sp.symbols("x", real=True)
    rho = sp.exp(-x**2 / (2 * sigma**2)) / (sigma * sp.sqrt(2 * sp.pi))
    log_rho = sp.expand_log(sp.log(rho), force=True)
    entropy = sp.simplify(-sp.integrate(sp.expand(rho * log_rho), (x, -sp.oo, sp.oo)))
    closed = sp.log(2 * sp.pi * sp.E * sigma**2) / 2
    ent_y = closed.subs(sigma, a * sigma)          # y = a x: rho_y is Gaussian of width a sigma, Jacobian |dy/dx| = a
    e = _eq("gci_entropy_law", "Entropy under change of variables (checked on a Gaussian)",
            GCI + ", equation (info:entropy_transformation)",
            r"I(\rho_x)=I(\rho_y)-\int\rho_y\ln\left|\frac{\partial y}{\partial x}\right|dV_y"
            r"\ \ \text{; for }y=ax,\ \rho\text{ Gaussian:}\ \ \tfrac12\ln(2\pi e\sigma^2)=\tfrac12\ln(2\pi e a^2\sigma^2)-\ln a",
            "The integral is evaluated for a Gaussian of width sigma and compared with the closed form; the law is "
            "then checked for y = a x, where the Jacobian is the constant a and the correction is ln a.",
            ["carcassi-information"])
    check(NAME, "the entropy of a Gaussian of width sigma is (1/2) ln(2 pi e sigma^2)",
          sp.simplify(entropy - closed) == 0, eq=e)
    check(NAME, "I(rho_x) = I(rho_y) - ln a for y = a x",
          sp.simplify(sp.expand_log(closed - (ent_y - sp.log(a)), force=True)) == 0, eq=e)
    BRIDGES[e.key] = ["Entropy under change of variables"]
    BRIDGES["gci_jacobian_bracket"] = ["Density under change of variables"]

    # a canonical linear map leaves the entropy of a Gaussian unchanged: det(S Sigma S^T) = det Sigma when det S = 1
    s11, s12, s21, s22, c11, c12, c22 = sp.symbols("s11 s12 s21 s22 c11 c12 c22", real=True)
    S = sp.Matrix([[s11, s12], [s21, s22]])
    Sigma = sp.Matrix([[c11, c12], [c12, c22]])
    new_det = sp.expand((S * Sigma * S.T).det())
    e = _eq("gci_canonical_entropy", "A canonical linear map preserves the entropy of a Gaussian",
            GCI + ", Section 2 (single degree of freedom)",
            r"I=\tfrac12\ln\!\big((2\pi e)^2\det\Sigma\big),\quad \Sigma\mapsto S\Sigma S^{T}"
            r"\ \Longrightarrow\ I'=I+\ln|\det S|",
            "For det S = 1 (the linear canonical maps of the plane) the entropy of a Gaussian is unchanged; for any other "
            "S it changes by ln|det S|, as the transformation law says.", ["carcassi-information"])
    check(NAME, "det(S Sigma S^T) = (det S)^2 det Sigma for a generic 2x2 S and symmetric Sigma",
          sp.expand(new_det - S.det() ** 2 * Sigma.det()) == 0, eq=e)
    d_, x_ = sp.symbols("d x", positive=True)       # d = |det S|, x = det Sigma
    check(NAME, "the entropy shift (1/2) ln(d^2 x) - (1/2) ln x equals ln d, with d = |det S|",
          sp.simplify(sp.expand_log(sp.log(d_**2 * x_) / 2 - sp.log(x_) / 2 - sp.log(d_), force=True)) == 0, eq=e)


# --------------------------------------------------------------------------------------------------
def _lagrangian():
    q, v, a = sp.symbols("q v a", real=True)
    L = sp.Function("L")(q, v)

    def D(f):                                     # total time derivative along a path with velocity v, acceleration a
        return sp.diff(f, q) * v + sp.diff(f, v) * a

    el = sp.diff(L, q) - D(sp.diff(L, v))
    expanded = sp.diff(L, q) - sp.diff(L, v, q) * v - sp.diff(L, v, v) * a
    printed = sp.diff(L, q) - sp.diff(L, v, q) * v + sp.diff(L, v, v) * a
    e = _eq("gcl_el_expansion", "The Euler-Lagrange equation expanded",
            GCL + ", one degree of freedom",
            r"\frac{\partial L}{\partial q}-\frac{d}{dt}\frac{\partial L}{\partial\dot q}"
            r"=\frac{\partial L}{\partial q}-\frac{\partial^2 L}{\partial q\,\partial\dot q}\dot q"
            r"-\frac{\partial^2 L}{\partial\dot q^2}\ddot q",
            "An equation in the acceleration with a unique solution if the second velocity derivative is not zero; if it "
            "is zero it is a constraint on L. The note prints a plus before the last term and, one line earlier, takes "
            "the velocity derivative of the total derivative of L in place of the total derivative of the velocity "
            "derivative; the two differ by dL/dq, and the sign is corrected here. Neither affects the note's argument.",
            ["carcassi-lagrangian"])
    check(NAME, "EL = L_q - L_qv v - L_vv a for a generic L(q, v)", sp.simplify(el - expanded) == 0, eq=e)
    check(NAME, "the printed sign (+ L_vv a) differs from the expansion by 2 L_vv a",
          sp.simplify(printed - expanded - 2 * sp.diff(L, v, v) * a) == 0 and sp.diff(L, v, v) != 0, eq=e)
    check(NAME, "d/dv (D L) = L_q + D(L_v), so replacing D(L_v) by d/dv (D L) is off by L_q",
          sp.simplify(sp.diff(D(L), v) - sp.diff(L, q) - D(sp.diff(L, v))) == 0, eq=e)
    BRIDGES[e.key] = ["Lagrangian acceleration", "Euler-Lagrange equation"]

    # degenerate case: L = U'(q) v + c v + b gives an identically satisfied equation and a path-independent action
    U = sp.Function("U")(q)
    c, b = sp.symbols("c b", real=True)
    Ld = sp.diff(U, q) * v + c * v + b
    el_d = sp.diff(Ld, q) - (sp.diff(sp.diff(Ld, v), q) * v + sp.diff(sp.diff(Ld, v), v) * a)
    t = sp.symbols("t", real=True)
    path = sp.Function("path")(t)
    along = Ld.subs({v: sp.diff(path, t)}).subs(q, path).doit()
    e = _eq("gcl_degenerate", "The degenerate Lagrangian has a path-independent action",
            GCL + ", the case d^2L/d\\dot q^2 = 0",
            r"L=R(q)\dot q+c\dot q+b\ \Longrightarrow\ \partial_qL-\tfrac{d}{dt}\partial_{\dot q}L\equiv0,"
            r"\quad S=\int_{q_0}^{q_1}\!R\,dq+c\,(q_1-q_0)+b\,(t_1-t_0)",
            "Where the velocity Hessian vanishes and the constraint holds, every path satisfies the equation and the "
            "action depends only on the end points (up to the term in b, which depends on the duration). Checked for "
            "an arbitrary R; the note's conjecture that only convex Lagrangians make the variational problem well "
            "defined is not tested.", ["carcassi-lagrangian"])
    check(NAME, "the Euler-Lagrange expression of R(q) v + c v + b is identically zero", sp.simplify(el_d) == 0, eq=e)
    check(NAME, "along any path L = d/dt [U(q) + c q + b t], so the action is U(q1) - U(q0) + c (q1 - q0) + b (t1 - t0)",
          sp.simplify((sp.diff(U.subs(q, path) + c * path + b * t, t)).doit() - along) == 0, eq=e)


# --------------------------------------------------------------------------------------------------
def _boosts():
    m, w, a, c, zeta = sp.symbols("m w a c zeta", positive=True)
    q, t, p, E = sp.symbols("q t p E", real=True)
    old = [q, t, p, E]
    # the two-form dq ^ dp - dt ^ dE in the basis (q, t, p, E)
    omega = sp.zeros(4, 4)
    omega[0, 2], omega[2, 0] = 1, -1
    omega[1, 3], omega[3, 1] = -1, 1

    # Galilean boost q^ = q + w t, t^ = t, p^ = p. Note's covector rule gives E^ = E - w p;
    # reading E as minus the time component of the covariant momentum gives E^ = E + w p.
    lit = two_form_pullback(omega, old, [q + w * t, t, p, E - w * p])
    fixed = two_form_pullback(omega, old, [q + w * t, t, p, E + w * p])
    expected_defect = sp.zeros(4, 4)
    expected_defect[1, 2], expected_defect[2, 1] = 2 * w, -2 * w
    e = _eq("gcb_galilean_two_form", "The extended two-form under a Galilean boost",
            GCB + ", extended phase space",
            r"\hat q=q+wt,\ \hat p=p,\ \hat E=E-wp:\ \ d\hat q\wedge d\hat p-d\hat t\wedge d\hat E"
            r"=dq\wedge dp-dt\wedge dE+2w\,dt\wedge dp\ ;%%BR%%"
            r"\hat E=E+wp:\ \ d\hat q\wedge d\hat p-d\hat t\wedge d\hat E=dq\wedge dp-dt\wedge dE",
            "With p transformed as a covector and E treated as the time component of that covector (the note's own rule), "
            "the two-form picks up 2 w dt^dp, as the note finds. The note's two-form, though, has dt^dE with a minus sign, "
            "which means E = -p_t, and then the covector rule gives E^ = E + w p, and the two-form is preserved. The "
            "convention, and not the physics, is what the note's TODO is about. This does not decide what the right "
            "transformation of the energy of a particle is.", ["carcassi-boosts"])
    check(NAME, "with E^ = E - w p the pullback is the two-form plus 2 w dt^dp (the note's result)",
          sp.simplify(lit - omega - expected_defect) == sp.zeros(4, 4), eq=e)
    check(NAME, "with E^ = E + w p the two-form is preserved", sp.simplify(fixed - omega) == sp.zeros(4, 4), eq=e)

    ch, sh = sp.cosh(zeta), sp.sinh(zeta)
    qh, th = q * ch + c * t * sh, q * sh / c + t * ch
    lit_L = two_form_pullback(omega, old, [qh, th, p * ch - E * sh / c, -c * p * sh + E * ch])
    fix_L = two_form_pullback(omega, old, [qh, th, p * ch + E * sh / c, c * p * sh + E * ch])
    e2 = _eq("gcb_lorentz_two_form", "The extended two-form under a Lorentz boost",
             GCB + ", extended phase space",
             r"\hat p=p\cosh\zeta+\frac Ec\sinh\zeta,\quad \hat E=E\cosh\zeta+cp\sinh\zeta\ \Longrightarrow\ "
             r"d\hat q\wedge d\hat p-d\hat t\wedge d\hat E=dq\wedge dp-dt\wedge dE",
             "The note's covariant rule (p^ = p cosh - E sinh / c, E^ = E cosh - c p sinh) does not preserve the "
             "two-form; with E = -p_t it does. With the note's rule the defect is 2 sinh^2(zeta) (dq^dp - dt^dE) - "
             "(sinh(2 zeta)/c) dq^dE + c sinh(2 zeta) dt^dp, of which the note's last line (cosh^2 dq^dp - dt^dE + "
             "2 v dt^dp) is an unfinished version.", ["carcassi-boosts"])
    check(NAME, "the note's covariant rule does not preserve dq^dp - dt^dE under a Lorentz boost",
          sp.simplify(lit_L - omega) != sp.zeros(4, 4), eq=e2)
    defect = sp.zeros(4, 4)
    sh2 = sp.sinh(zeta) ** 2
    defect[0, 2], defect[2, 0] = 2 * sh2, -2 * sh2
    defect[1, 3], defect[3, 1] = -2 * sh2, 2 * sh2
    defect[0, 3], defect[3, 0] = -sp.sinh(2 * zeta) / c, sp.sinh(2 * zeta) / c
    defect[1, 2], defect[2, 1] = c * sp.sinh(2 * zeta), -c * sp.sinh(2 * zeta)
    check(NAME, "the defect of the note's rule is 2 sinh^2 (dq^dp - dt^dE) - (sinh 2zeta / c) dq^dE + c sinh 2zeta dt^dp",
          sp.simplify((sp.simplify(lit_L - omega) - defect).rewrite(sp.exp)) == sp.zeros(4, 4), eq=e2)
    check(NAME, "with E = -p_t the Lorentz boost preserves dq^dp - dt^dE", sp.simplify(fix_L - omega) == sp.zeros(4, 4),
          eq=e2)
    check(NAME, "the Galilean boost is the c -> infinity limit of the Lorentz boost with E = -p_t",
          sp.limit(qh.subs(zeta, w / c), c, sp.oo) == q + w * t and sp.limit(th.subs(zeta, w / c), c, sp.oo) == t, eq=e2)

    # standard phase space: H = H_b - w p; the kinetic Hamiltonian in boosted coordinates
    Hb = p**2 / (2 * m)
    V = sp.Function("V")(q + w * t)
    H = Hb + V - w * p
    qdot = sp.diff(H, p)
    e3 = _eq("gcb_standard_boost", "The Hamiltonian under a boost in standard phase space",
             GCB + ", standard phase space",
             r"H=\hat H-wp,\qquad \frac{p^2}{2m}-wp=\frac{(p-mw)^2}{2m}-\frac12mw^2,\qquad \hat H\mapsto\hat H/a"
             r"\ \text{under}\ \hat t=at",
             "With q^ = q + w t and p^ = p, the velocity of q is the velocity of q^ minus w, which needs H = H^ - w p; "
             "completing the square gives the note's shifted momentum p - m w. A change of time unit t^ = a t leaves "
             "dq^dp alone and rescales the Hamiltonian by 1/a. The first statement treats t as a constant and then as an "
             "independent variable, which is the note's point.", ["carcassi-boosts"])
    check(NAME, "dq/dt = dH/dp equals dq^/dt - w for p^ = p, with dq^/dt = p/m", sp.simplify(qdot - (p / m - w)) == 0, eq=e3)
    check(NAME, "p^2/(2m) - w p = (p - m w)^2/(2m) - m w^2/2",
          sp.simplify(Hb - w * p - ((p - m * w) ** 2 / (2 * m) - m * w**2 / 2)) == 0, eq=e3)
    Hs = Hb / a
    check(NAME, "t^ = a t, q^ = q, p^ = p: dq^/dt^ = (1/a) dq/dt = dH_s/dp requires H_s = H/a",
          sp.simplify(sp.diff(Hs, p) - sp.diff(Hb, p) / a) == 0, eq=e3)
    lit_t = two_form_pullback(omega, old, [q, a * t, p, E / a])
    check(NAME, "t^ = a t, E^ = E/a preserves dq^dp - dt^dE", sp.simplify(lit_t - omega) == sp.zeros(4, 4), eq=e3)
    BRIDGES[e3.key] = ["Galilean shift of the Hamiltonian", "Time-unit change of the Hamiltonian"]


# --------------------------------------------------------------------------------------------------
def _fluid_and_spin():
    x, t = sp.symbols("x t", real=True)
    hbar, m = sp.symbols("hbar m", positive=True)
    r = sp.Function("r", real=True)(x, t)
    th = sp.Function("theta", real=True)(x, t)
    V = sp.Function("V", real=True)(x, t)
    psi = r * sp.exp(sp.I * th)
    lhs = sp.I * hbar * sp.diff(psi, t) + hbar**2 / (2 * m) * sp.diff(psi, x, 2) - V * psi
    reduced = sp.expand(sp.simplify(lhs * sp.exp(-sp.I * th)))
    re_part = sp.simplify(reduced.coeff(sp.I, 0))
    im_part = sp.simplify(reduced.coeff(sp.I, 1))
    rt, rx, rxx = sp.diff(r, t), sp.diff(r, x), sp.diff(r, x, 2)
    tht, thx, thxx = sp.diff(th, t), sp.diff(th, x), sp.diff(th, x, 2)
    want_re = -hbar * r * tht + hbar**2 / (2 * m) * (rxx - r * thx**2) - V * r
    want_im = hbar * rt + hbar**2 / (2 * m) * (2 * rx * thx + r * thxx)
    e = _eq("gcq_madelung_parts", "The Schrödinger equation in polar form",
            GCQ + ", the Schroedinger equation with psi = r e^{i theta}",
            r"i\hbar\partial_t\psi=-\frac{\hbar^2}{2m}\partial_x^2\psi+V\psi\ \Longleftrightarrow\ "
            r"\begin{cases}\hbar\,\partial_t r=-\frac{\hbar^2}{2m}\big(2\,\partial_xr\,\partial_x\theta+r\,\partial_x^2\theta\big)\\"
            r"-\hbar r\,\partial_t\theta=-\frac{\hbar^2}{2m}\big(\partial_x^2r-r(\partial_x\theta)^2\big)+Vr\end{cases}",
            "One space dimension. The note writes the real and imaginary parts of the equation divided by e^{i theta}; "
            "the printed system omits the plus sign between the two terms of its first line, which the check restores.", ["carcassi-fluid"])
    check(NAME, "the imaginary part is hbar r_t + (hbar^2/2m)(2 r_x theta_x + r theta_xx)",
          sp.simplify(im_part - want_im) == 0, eq=e)
    check(NAME, "the real part is -hbar r theta_t + (hbar^2/2m)(r_xx - r theta_x^2) - V r",
          sp.simplify(re_part - want_re) == 0, eq=e)

    rho = r**2
    u = hbar * thx / m
    cont = sp.diff(rho, t) + sp.diff(rho * u, x)
    e2 = _eq("gcq_continuity", "The continuity equation from the imaginary part",
             GCQ + ", the imaginary part",
             r"\rho=r^2,\ u=\frac{\hbar}{m}\partial_x\theta:\qquad \partial_t\rho+\partial_x(\rho u)=\frac{2r}{\hbar}\cdot"
             r"\Big[\hbar\partial_tr+\frac{\hbar^2}{2m}(2\partial_xr\partial_x\theta+r\partial_x^2\theta)\Big]",
             "So the imaginary part of the Schroedinger equation is the continuity equation of a fluid with density r^2 and "
             "velocity hbar theta_x / m.", ["carcassi-fluid"])
    check(NAME, "d_t rho + d_x(rho u) = (2 r/hbar) * (imaginary part)", sp.simplify(cont - 2 * r / hbar * want_im) == 0,
          eq=e2)
    BRIDGES[e2.key] = ["Continuity equation", "Madelung velocity"]

    Qp = -hbar**2 * rxx / (2 * m * r)
    energy = -hbar * tht
    hj = energy - (Qp + m * u**2 / 2 + V)
    e3 = _eq("gcq_madelung_energy", "The Madelung energy",
             GCQ + ", the real part",
             r"E=-\hbar\,\partial_t\theta=-\frac{\hbar^2}{2m}\frac{\partial_x^2r}{r}+\tfrac12mu^2+V",
             "The real part of the equation divided by r. The first term is the quantum potential Q, which has the "
             "dimension of an energy and vanishes for a plane wave; the rest is the classical Hamilton-Jacobi form.",
             ["carcassi-fluid"])
    check(NAME, "E - (Q + m u^2/2 + V) = (real part)/r", sp.simplify(hj - want_re / r) == 0, eq=e3)
    BRIDGES[e3.key] = ["Madelung energy", "Schrodinger equation (time-dependent)"]

    # plane wave, and circulation
    k, om = sp.symbols("k omega", positive=True)
    plane = sp.exp(sp.I * (k * x - om * t))
    resid = sp.simplify(sp.I * hbar * sp.diff(plane, t) + hbar**2 / (2 * m) * sp.diff(plane, x, 2))
    n, L = sp.symbols("n L", positive=True)
    e4 = _eq("gcq_quantised_circulation", "A plane wave and the quantised circulation",
             GCQ + ", the circulation of the flow",
             r"\hbar\omega=\frac{\hbar^2k^2}{2m}=\tfrac12mu^2,\ u=\frac{\hbar k}{m};\qquad "
             r"\theta(x+L)=\theta(x)+2\pi n\ \Longrightarrow\ \oint mu\,dx=2\pi n\hbar",
             "A plane wave has r constant, so Q = 0 and the energy is the kinetic energy of the flow. A single-valued "
             "wavefunction on a loop of length L has a phase that winds an integer number of times, so for the uniform "
             "flow k = 2 pi n / L and the circulation m u L is 2 pi n hbar.", ["carcassi-fluid"])
    check(NAME, "a plane wave solves the free Schroedinger equation iff hbar omega = hbar^2 k^2 / 2m",
          sp.simplify(resid.subs(om, hbar * k**2 / (2 * m))) == 0 and sp.simplify(resid) != 0, eq=e4)
    check(NAME, "for theta = 2 pi n x / L the circulation m u L equals 2 pi n hbar",
          sp.simplify(m * (hbar * sp.diff(2 * sp.pi * n * x / L, x) / m) * L - 2 * sp.pi * n * hbar) == 0, eq=e4)
    BRIDGES[e4.key] = ["Madelung circulation"]

    # spin 1/2 on the sphere with coordinates (theta, s_z) and omega = dtheta ^ ds_z
    ph, sz = sp.symbols("phi s_z", real=True)
    sx_, sy_ = sp.sqrt(1 - sz**2) * sp.cos(ph), sp.sqrt(1 - sz**2) * sp.sin(ph)

    def pb(f, g):
        return sp.simplify(sp.diff(f, ph) * sp.diff(g, sz) - sp.diff(g, ph) * sp.diff(f, sz))

    e5 = _eq("gcf_spin_brackets", "The spin-1/2 phase space and its brackets",
             GCF + ", non relativistic spin 1/2",
             r"s=(\sqrt{1-s_z^2}\cos\theta,\ \sqrt{1-s_z^2}\sin\theta,\ s_z),\ \ \{f,g\}=\partial_\theta f\partial_{s_z}g"
             r"-\partial_\theta g\partial_{s_z}f\ \Longrightarrow\ \{s_i,s_j\}=\epsilon_{ijk}s_k",
             "The two-dimensional phase space with form d theta ^ d s_z is the unit sphere, and the brackets of its "
             "embedding coordinates are those of so(3). The note then writes {s_i, H} = eps_ijk B^i s_k for H = B^i s_i; "
             "the index of B in the sum should be j, which the second check uses.", ["carcassi-field"])
    check(NAME, "{s_x, s_y} = s_z", sp.simplify(pb(sx_, sy_) - sz) == 0, eq=e5)
    check(NAME, "{s_y, s_z} = s_x", sp.simplify(pb(sy_, sz) - sx_) == 0, eq=e5)
    check(NAME, "{s_z, s_x} = s_y", sp.simplify(pb(sz, sx_) - sy_) == 0, eq=e5)
    Bx, By, Bz = sp.symbols("B_x B_y B_z", real=True)
    Hspin = Bx * sx_ + By * sy_ + Bz * sz
    s_vec = [sx_, sy_, sz]
    B_vec = [Bx, By, Bz]
    ok = all(sp.simplify(pb(s_vec[i], Hspin)
                         - sum(sp.LeviCivita(i, j, kk) * B_vec[j] * s_vec[kk] for j in range(3) for kk in range(3))) == 0
             for i in range(3))
    check(NAME, "{s_i, B_j s_j} = eps_ijk B_j s_k", ok, eq=e5)
    check(NAME, "the unit-vector constraint s_x^2 + s_y^2 + s_z^2 = 1",
          sp.simplify(sx_**2 + sy_**2 + sz**2 - 1) == 0, eq=e5)
    BRIDGES[e5.key] = ["Unit spin vector"]


# --------------------------------------------------------------------------------------------------
def _field_theory():
    eta = sp.diag(-1, 1, 1, 1)
    u = sp.Matrix(sp.symbols("u0:4", real=True))            # u^a = d_s x^a, the direction of evolution
    phi_d = sp.Matrix(sp.symbols("f0:4", real=True))        # d_a phi
    pi, Hd = sp.symbols("pi Hd", real=True)
    # T^mu_alpha = delta^mu_alpha H + pi^mu d_alpha phi - delta^mu_alpha pi^beta d_beta phi, with pi^mu = pi u^mu
    pi_up = pi * u
    pi_dot = sum(pi_up[b] * phi_d[b] for b in range(4))
    T = sp.Matrix(4, 4, lambda mu, al: (Hd if mu == al else 0) + pi_up[mu] * phi_d[al] - (pi_dot if mu == al else 0))
    contraction = sp.simplify(T * u - Hd * u)
    e = _eq("gcf_energy_momentum", "The energy-momentum tensor along the evolution",
            GCF + ", link between energy-momentum and the Hamiltonian",
            r"T^\mu{}_\alpha=\delta^\mu_\alpha\mathcal H+\pi^\mu\partial_\alpha\phi-\delta^\mu_\alpha\pi^\beta\partial_\beta\phi,"
            r"\ \ \pi^\mu=\pi\,\partial_sx^\mu\ \Longrightarrow\ T^\mu{}_\alpha\,\partial_sx^\alpha=\mathcal H\,\partial_sx^\mu",
            "The generator of translations along the evolution direction is the Hamiltonian density along it: the terms "
            "in pi cancel for any evolution direction. Checked with four independent components.", ["carcassi-field"])
    check(NAME, "T^mu_alpha u^alpha = H u^mu for arbitrary u^alpha, d_alpha phi and pi", contraction == sp.zeros(4, 1), eq=e)

    # is d^a s = -d_s x^a?  Only if the evolution direction is normal to the surfaces of equal s.
    g_low = sp.Matrix(sp.symbols("g0:4", real=True))        # d_alpha s
    g_up = eta.inv() * g_low
    norm = sp.simplify((g_low.T * g_up)[0])
    lam = sp.symbols("lambda", real=True)
    u_par = lam * g_up                                       # evolution along the gradient direction
    cond = sp.simplify((g_low.T * u_par)[0] - lam * norm)    # d_alpha s u^alpha = lambda (d s . d s)
    sol = sp.solve(sp.Eq(lam * norm, 1), lam)
    w = sp.Matrix(sp.symbols("w0:4", real=True))
    w = w - (g_low.T * w)[0] / norm * g_up                  # a vector with g . w = 0
    u_gen = -g_up + w
    e2 = _eq("gcf_gradient_of_s", "When the evolution direction is minus the gradient of s",
             GCF + ", \"Is this true\"",
             r"\partial_\alpha s\,\partial^\alpha s=-1,\ \ \partial_\alpha s\,\partial_sx^\alpha=1\ \Longrightarrow\ "
             r"\partial^\alpha s=-\partial_sx^\alpha\ \text{iff}\ \partial_sx^\alpha\parallel\partial^\alpha s",
             "The note asks whether the gradient of s is minus the evolution vector, all at equal s_perp. The two "
             "normalisations alone do not give it; they do if the evolution is perpendicular to the surfaces of equal s, "
             "which is what the subscript perp says. Then pi^alpha = -pi d^alpha s.", ["carcassi-field"])
    unit = {g_low[0]: sp.sqrt(1 + g_low[1] ** 2 + g_low[2] ** 2 + g_low[3] ** 2)}      # imposes d_a s d^a s = -1
    check(NAME, "d_a s d^a s = -1 for g_0 = sqrt(1 + g_1^2 + g_2^2 + g_3^2)", sp.simplify(norm.subs(unit) + 1) == 0, eq=e2)
    check(NAME, "if u^a = lambda d^a s and d_a s u^a = 1, then lambda = -1 once d_a s d^a s = -1",
          len(sol) == 1 and sp.simplify(sol[0].subs(unit) + 1) == 0, eq=e2)
    check(NAME, "a u^a = -d^a s + w^a with g.w = 0 has the same d_a s u^a but is not -d^a s",
          sp.simplify((g_low.T * u_gen)[0] - (g_low.T * (-g_up))[0]) == 0
          and sp.simplify(u_gen - (-g_up)) != sp.zeros(4, 1), eq=e2)


# --------------------------------------------------------------------------------------------------
def _holds(name, **values):
    """Does the knowledge-base equation `name` hold for symbol values given as sympy expressions?"""
    rel = kb.equation(name).relation()
    sub = {sp.Symbol(k): v for k, v in values.items()}
    return sp.simplify(sp.expand_log(sp.expand((rel.lhs - rel.rhs).subs(sub)), force=True)) == 0


def _knowledge_base_readings():
    """The nine knowledge-base equations of kb_carcassi.py, each checked against the computation it quotes."""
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
    BRIDGES[e.key] = [x[0] for x in __import__("kb_carcassi").EQUATIONS]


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


# --------------------------------------------------------------------------------------------------
def _hartshorn_romanov():
    """Four statements of 'Gauging the Monotile' [HRG] recomputed here, and their place in the graph (Appendix C)."""
    # (1) the levels: dim H_k = invariants of 12 spin-1/2 punctures at level k = closed 12-step walks on the path A_{k+1}
    def invariants(k, n=12):
        A = sp.zeros(k + 1, k + 1)
        for i in range(k):
            A[i, i + 1] = A[i + 1, i] = 1
        return (A**n)[0, 0]
    quoted = [1, 32, 89, 122, 131, 132]
    got = [invariants(k) for k in range(1, 7)]
    e = _eq("ghr_levels", "The gauge-invariant space at each level",
            "derived: the dimensions quoted in [HRG] Eq. (2), recomputed from the fusion rule of spin 1/2",
            r"\dim\mathcal H_k=(A_{k+1}^{12})_{00}:\ 1,\,32,\,89,\,122,\,131,\,132=C_6,\ \ k=1,\dots,6;\quad "
            r"\dim\mathcal H_2=2^5,\ \ S_{\max}=\ln\dim\mathcal H_k",
            "The paper reads each of twelve cone-point bits as a spin-1/2 puncture and keeps the SU(2)-invariant states, with a "
            "level k from the skein quantisation. The number of invariant states is the number of closed walks of twelve steps "
            "from the end node of the path with k+1 nodes (the fusion graph of spin 1/2 at level k). The graph recomputes the "
            "six numbers the paper gives, the limit 132 = C_6 (the Catalan number, the invariants of twelve spins without a level), "
            "and level 2: 32 = 2^5, the even-parity half of 2^6, the Fock space of the six complex fermions of twelve "
            "Majorana modes, as the paper says. Whether the model is the skein quantisation away from the icosahedron is assumed "
            "in the paper and not tested here. The logarithm of a dimension is the entropy of the uniform state of the register, "
            "the finite counterpart of the entropy of [GCI], which is relative to a measure.",
            ["hr-gauging-monotile", "carcassi-information"], kind="derived")
    check(NAME, "closed 12-step walks on the paths A_2 ... A_7 are 1, 32, 89, 122, 131, 132, the paper's dimensions", got == quoted, eq=e)
    check(NAME, "the limit is the Catalan number C_6 = 132, and k = 7 adds nothing", sp.catalan(6) == 132 and invariants(7) == 132, eq=e)
    check(NAME, "level 2: 32 = 2^5, half of the 2^6 states of six fermion modes", invariants(2) == 2**5, eq=e)
    check(NAME, "the largest entropy of the register falls from ln 132 to ln 32 to ln 1 as the level falls",
          float(sp.log(132)) > float(sp.log(32)) > float(sp.log(1)) == 0, eq=e)
    BRIDGES[e.key] = ["Entropy under change of variables"]

    # (2) the radius of Result 2: R_{n+1} = R_n + r lam^n + D lam^{n+1}, lam^2 = 4 + sqrt 15
    lam = sp.sqrt(4 + sp.sqrt(15))
    r_, D_ = 10, sp.Rational(7, 2)
    x_ = sp.symbols("x")
    fixed = sp.solve(sp.Eq(x_, x_ / lam + r_ / lam + D_), x_)[0]            # x_n = R_n / lam^n
    rho = sp.simplify((r_ + D_ * lam) / (lam - 1))
    e2 = _eq("ghr_hole_radius", "The radius of a hole that fixes a Spectre tiling",
             "derived: Eq. (3) of [HRG], recomputed; the Spectre factor is the library's",
             r"R_{n+1}=R_n+r\lambda^n+D\lambda^{n+1},\ \ \lambda^2=\mu=4+\sqrt{15}\ \Longrightarrow\ "
             r"\lim_{n\to\infty}\frac{R_n}{\lambda^n}\le\rho_*=\frac{r+D\lambda}{\lambda-1}\approx 11.0\ (r=10,\ D=3.5)",
             "A finite difference of two tilings at level n has a radius that grows with the length factor lambda, the square "
             "root of the library's area factor mu; the ratio of the radius to lambda^n settles at the fixed point of a "
             "linear map, which is the paper's bound 11.0. The graph checks the algebra and the tie to the library's factor. "
             "The constants r = 10 and D = 3.5 are the paper's numerical estimates (r a lower estimate), and the step that "
             "a hole of that size has one filling is the paper's, searched in floating point, not proved.",
             ["hr-gauging-monotile", "hartshorn-romanov"], kind="derived")
    check(NAME, "the fixed point of x -> x/lam + r/lam + D is (r + D lam)/(lam - 1)", sp.simplify(fixed - rho) == 0, eq=e2)
    check(NAME, "rho_* = 10.98, which the paper rounds to 11.0", 10.97 < float(rho) < 10.98, eq=e2)
    check(NAME, "lam^2 is the library's inflation factor 4 + sqrt 15, a root of mu^2 = 8 mu - 1",
          _holds("Spectre inflation factor", mu=lam**2) and _holds("Spectre inflation quadratic", mu=lam**2), eq=e2)
    check(NAME, "the map is a contraction for lam > 1, so the limit exists: 1/lam < 1", float(1 / lam) < 1, eq=e2)
    BRIDGES[e2.key] = ["Spectre inflation factor", "Spectre inflation quadratic"]

    # (3) the boundary bound of Result 20 against the library's area law
    n_, G, hbar, c, A = sp.symbols("n G hbar c A", positive=True)
    e3 = _eq("ghr_boundary_bound", "The bound on a region's entropy by its boundary",
             "derived: Eq. (44)-(45) of [HRG] counted exactly; set beside the library's Bekenstein-Hawking count",
             r"\#\{\text{flux configurations at fixed charge}\}=2^{|\partial R|-1}\ \Rightarrow\ S\le(|\partial R|-1)\ln2;"
             r"%%BR%%\ \ \ln W=\frac{A}{4\ell_P^2}\ \Rightarrow\ \ln 2\ \text{per edge}\iff A_{\rm edge}=4\ln2\,\ell_P^2",
             "Taking the product of the gauge constraint over a region leaves the boundary link parities as the only free "
             "bits, with one fixed by the enclosed charge: 2^(n-1) configurations for n cut edges, hence an entropy of at most "
             "(n-1) ln 2. The count is exact; that the ground states saturate it is the paper's numerical result on the states "
             "tested, and the bound for the geometric sector rests on its gap assumption. Beside the library's count of states "
             "of a region, A/(4 l_P^2), one edge carries ln 2 when it has area 4 ln 2 Planck areas. That is a reading of the "
             "two formulas side by side, not a derivation of the area law and not a claim of the papers; the speculative "
             "proposal of [HBT] is of this kind and is not tested here.",
             ["hr-gauging-monotile", "hartshorn-bit-threads", "banks-observers"], kind="derived")
    check(NAME, "the free boundary bits at fixed charge: even-parity strings of n bits number 2^(n-1)",
          all(sum(1 for b in range(2**m) if bin(b).count("1") % 2 == 0) == 2**(m - 1) for m in range(1, 9)), eq=e3)
    check(NAME, "ln 2^(n-1) = (n - 1) ln 2", sp.simplify(sp.expand_log(sp.log(2**(n_ - 1)), force=True) - (n_ - 1) * sp.log(2)) == 0, eq=e3)
    lP2 = hbar * G / c**3
    check(NAME, "ln W = c^3 A / (4 G hbar) = ln 2 exactly when A = 4 ln 2 l_P^2",
          sp.simplify((c**3 * (4 * sp.log(2) * lP2) / (4 * G * hbar)) - sp.log(2)) == 0, eq=e3)
    BRIDGES[e3.key] = ["Boltzmann entropy", "Bekenstein-Hawking entropy"]

    # (4) mirror and conjugation on the pair (chi4, Phi): Eq. (12)
    chi, Phi = sp.symbols("chi Phi")
    R = lambda f: f.subs({chi: -chi, Phi: -Phi}, simultaneous=True)
    K = lambda f: f.subs({Phi: -Phi}, simultaneous=True)
    e4 = _eq("ghr_reflections", "Mirror and complex conjugation on handedness and flux",
             "derived: Eq. (12) of [HRG], computed on the monomials",
             r"R:(\chi,\Phi)\mapsto(-\chi,-\Phi),\ \ K:(\chi,\Phi)\mapsto(\chi,-\Phi),\ \ RK:(\chi,\Phi)\mapsto(-\chi,\Phi);"
             r"\quad K(c\,\chi\Phi)=-c\,\chi\Phi",
             "Two involutions on the pair (the handedness of the tiling, the flux of the quantised theory): the mirror R flips "
             "both, the complex conjugation K of the tiling basis flips the flux only. Their product flips the handedness only, "
             "and a term linear in both is odd under K and so absent from a description symmetric under K. If K is read as time "
             "reversal, the tiling gives a hand and no arrow, which agrees in kind with the paper's own negative on an arrow. "
             "It is a statement about the symmetry assignments, which are the paper's.",
             ["hr-gauging-monotile", "kiefer-time"], kind="derived")
    check(NAME, "R and K are involutions that commute", all(sp.expand(f(f(m)) - m) == 0 for f in (R, K) for m in (chi, Phi, chi * Phi))
          and sp.expand(R(K(chi * Phi)) - K(R(chi * Phi))) == 0, eq=e4)
    check(NAME, "R K flips chi and keeps Phi", sp.expand(R(K(chi)) + chi) == 0 and sp.expand(R(K(Phi)) - Phi) == 0, eq=e4)
    check(NAME, "the product chi Phi is even under R and odd under K", sp.expand(R(chi * Phi) - chi * Phi) == 0
          and sp.expand(K(chi * Phi) + chi * Phi) == 0, eq=e4)
