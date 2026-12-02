"""Gabriele Carcassi's results, as data for the knowledge graph (knowledgebase.py).

Data only. knowledgebase.py appends these tables to its EXTRA_* lists, so the equations below
are nodes of the same graph as the rest: each has a readings table (which quantity each letter
denotes), and two of them may be joined only on a quantity both declare. The sympy-checked
versions of the same statements are in models/carcassi.py.

Sources are the chapters of the book in this repository (the physics repository), in their tiny_
editions: the Hamiltonian-information paper (2017), the notes on the Lagrangian and on Galilean
and Lorentz transformations in phase space (2017), the field-theory notes (which include the Dirac equation
and the classical spin) and the fluid-dynamics notes (the Madelung form of the Schroedinger equation). Letters are renamed where the book's letter would collide with another reading in the
graph (the boost speed is w, not v, so that it is never confused with a particle's speed).
"""

REPO = "brentharts/physics: "

ENTRY = "carcassi"
ENTRY_TITLE = ("GC", "The foundations of physics: Gabriele Carcassi's derivation, notes and Hamiltonian information "
                     "(the physics repository)")

QUANTITIES = [
    ("coordinate density", "1",
     "A density written in a chosen coordinate system: probability or mass per unit coordinate volume. It is not a "
     "function of the point, because it changes with the coordinates by the Jacobian. Its dimension is bookkept as 1 "
     "here because the ratio of the two coordinate volumes is carried by the Jacobian.",
     "Probability_density_function"),
    ("jacobian determinant", "1",
     "The absolute value of the determinant of the matrix of partial derivatives of the new coordinates with respect "
     "to the old: the factor by which a volume element is scaled. It is 1 exactly for the canonical transformations "
     "of a phase space with one degree of freedom.", "Jacobian_matrix_and_determinant"),
    ("information entropy", "1",
     "minus the integral of a density times its logarithm, in nats. For a density over a continuous variable it is "
     "relative to the coordinates, so it changes by the logarithm of the Jacobian when they change.",
     "Entropy_(information_theory)"),
    ("wave number", "L^-1", "The rate at which the phase of a wave advances with position.", "Wavenumber"),
    ("winding number", "1", "The number of times a phase goes round a closed loop.", "Winding_number"),
    ("quantum potential", "M L^2 T^-2",
     "The term -hbar^2 (laplacian r) / (2 m r) of the Madelung form of the Schroedinger equation, where r is the "
     "amplitude of the wavefunction. It has the dimension of an energy.", "Quantum_potential"),
    ("potential energy", "M L^2 T^-2", "The energy a system has by virtue of its position in a field.",
     "Potential_energy"),
    ("time-unit scale", "1",
     "The factor a in a change of time unit t' = a t. The Hamiltonian is not invariant under it; it changes like the "
     "time component of a covector.", "Units_of_measurement"),
    ("kinetic Hessian", "M",
     "The second derivative of the Lagrangian with respect to the velocity, d2L/dv2. When it vanishes the "
     "Euler-Lagrange equation no longer determines the acceleration.", "Hessian_matrix"),
    ("generalised force", "M L T^-2", "The derivative of the Lagrangian with respect to the coordinate, dL/dq.",
     "Generalized_forces"),
    ("velocity coupling", "M T^-1", "The mixed derivative of the Lagrangian, d2L/dq dv.", "Lagrangian_mechanics"),
]

# (name, field, latex, source, wikipedia slug, blurb)
EQUATIONS = [
    ("Density under change of variables", "Information theory", r"\rho_x = \rho_y J",
     REPO + "2017HamiltonianInformation/tiny_hamiltonianInformation.tex, equation (info:density_transformation)",
     "Probability_density_function",
     "A density changes with the coordinates: the density in x is the density in y times the Jacobian of y with "
     "respect to x. A distribution is a number attached to a point only if the Jacobian is 1."),
    ("Entropy under change of variables", "Information theory", r"I_x = I_y - \ln J",
     REPO + "2017HamiltonianInformation/tiny_hamiltonianInformation.tex, equation (info:entropy_transformation), "
            "for a Jacobian that is constant",
     "Entropy_(information_theory)",
     "Information entropy of a continuous density is not absolute. For a constant Jacobian the entropy in x is the "
     "entropy in y minus the logarithm of J; in general the correction is the y-average of ln J."),
    ("Madelung velocity", "Quantum mechanics", r"u = \frac{\hbar k}{m}",
     REPO + "2018FluidDynamicsQuantumNotes/tiny_notes.tex (u = hbar grad theta / m, for theta = k x)",
     "Quantum_potential",
     "Writing the wavefunction as r exp(i theta), the gradient of the phase over the mass is a velocity. Here the "
     "phase is a plane wave of wave number k."),
    ("Madelung circulation", "Quantum mechanics", r"m u L = 2 \pi n \hbar",
     REPO + "2018FluidDynamicsQuantumNotes/tiny_notes.tex (the circulation of m u is 2 pi n hbar)",
     "Quantum_potential",
     "A single-valued wavefunction on a loop of length L has a phase that winds an integer number of times, so the "
     "circulation of the Madelung velocity is quantised."),
    ("Madelung energy", "Quantum mechanics", r"E = Q + \frac{1}{2} m u^{2} + V",
     REPO + "2018FluidDynamicsQuantumNotes/tiny_notes.tex (the real part of the Schroedinger equation)",
     "Quantum_potential",
     "The real part of the Schroedinger equation in polar form: the energy E = -hbar d theta / dt is a quantum "
     "potential, the kinetic energy of the flow velocity, and the potential."),
    ("Galilean shift of the Hamiltonian", "Classical mechanics", r"H = H_b - w p",
     REPO + "Notes/tiny_GalileanLorentzTransformationInPhaseSpace.tex, standard phase space",
     "Galilean_transformation",
     "Under a Galilean boost of speed w, with the momentum transformed as a covector, the Hamiltonian cannot be "
     "invariant: the old one is the boosted one minus w p."),
    ("Time-unit change of the Hamiltonian", "Classical mechanics", r"H_s = \frac{H}{a}",
     REPO + "Notes/tiny_GalileanLorentzTransformationInPhaseSpace.tex, standard phase space",
     "Units_of_measurement",
     "Changing the unit of time by a factor a is canonical in the sense that dq and dp are untouched, but the "
     "Hamiltonian changes by 1/a, as the time component of a covector does."),
    ("Unit spin vector", "Quantum mechanics", r"s_x^{2} + s_y^{2} + s_z^{2} = 1",
     REPO + "2015FieldTheory/tiny_fieldTheory.tex, non relativistic spin 1/2",
     "Bloch_sphere",
     "The classical spin-1/2 state space is the sphere with coordinates (theta, s_z); the components of the unit "
     "vector satisfy the constraint, and their Poisson brackets close as the so(3) algebra."),
    ("Lagrangian acceleration", "Classical mechanics", r"K a = G - B v",
     REPO + "Notes/tiny_UnderstandingLagrangian.tex, one degree of freedom",
     "Euler%E2%80%93Lagrange_equation",
     "The Euler-Lagrange equation for one degree of freedom, written as an equation in the acceleration a: K is "
     "d2L/dv2, G is dL/dq and B is d2L/dq dv. It determines a only when K does not vanish."),
]

READINGS = {
    "Density under change of variables": {"rho_x": "coordinate density", "rho_y": "coordinate density",
                                          "J": "jacobian determinant"},
    "Entropy under change of variables": {"I_x": "information entropy", "I_y": "information entropy",
                                          "J": "jacobian determinant"},
    "Madelung velocity": {"u": "speed", "hbar": "reduced planck constant", "k": "wave number", "m": "mass"},
    "Madelung circulation": {"m": "mass", "u": "speed", "L": "length", "pi": "pi", "n": "winding number",
                             "hbar": "reduced planck constant"},
    "Madelung energy": {"E": "energy", "Q": "quantum potential", "m": "mass", "u": "speed",
                        "V": "potential energy"},
    "Galilean shift of the Hamiltonian": {"H": "energy", "H_b": "energy", "w": "speed", "p": "momentum"},
    "Time-unit change of the Hamiltonian": {"H_s": "energy", "H": "energy", "a": "time-unit scale"},
    "Unit spin vector": {"s_x": "spin variable", "s_y": "spin variable", "s_z": "spin variable"},
    "Lagrangian acceleration": {"K": "kinetic Hessian", "a": "acceleration", "G": "generalised force",
                                "B": "velocity coupling", "v": "speed"},
}

LINKS = [
    ("Density under change of variables", "DEFINES", "Entropy under change of variables",
     "the density equation fixes the Jacobian that the entropy shift then uses"),
    ("Madelung velocity", "DEFINES", "Madelung circulation", "the velocity whose circulation is quantised"),
    ("Madelung energy", "FIELD", "Schrodinger equation (time-dependent)",
     "the real part of the Schroedinger equation, in polar form"),
    ("Madelung velocity", "FIELD", "Continuity equation",
     "the imaginary part of the Schroedinger equation is the continuity equation for rho = r^2 and the flow u"),
    ("Lagrangian acceleration", "SPECIALISES", "Euler-Lagrange equation",
     "one degree of freedom, expanded with the chain rule"),
    ("Galilean shift of the Hamiltonian", "FIELD", "Time-unit change of the Hamiltonian",
     "two changes of coordinates under which the Hamiltonian is not invariant"),
]

# the manuscripts and notes themselves, as references (kind "article" in the bibliography)
REFERENCES = {
    "carcassi-derivation": dict(
        tag="GCD", entry=ENTRY, authors="G. Carcassi, C. A. Aidala, D. J. Baker and L. Bieri",
        title="From Physical Assumptions to Classical and Quantum Hamiltonian and Lagrangian Particle Mechanics",
        year=2018, url="https://github.com/brentharts/physics/tree/master/2015CompleteDerivation",
        note="Chapter 1 of the physics repository's book; first written in 2015, last revised 25 April 2018.",
        status="Manuscript as kept in the repository."),
    "carcassi-information": dict(
        tag="GCI", entry=ENTRY, authors="G. Carcassi and C. A. Aidala",
        title="Hamiltonian Mechanics Is Conservation of Information",
        year=2017, url="https://github.com/brentharts/physics/tree/master/2017HamiltonianInformation",
        note="Work in progress, 14 November 2017.", status="Manuscript as kept in the repository."),
    "carcassi-lagrangian": dict(
        tag="GCL", entry=ENTRY, authors="G. Carcassi",
        title="Notes on Understanding the Lagrangian",
        year=2017, url="https://github.com/brentharts/physics/blob/master/Notes/UnderstandingLagrangian.tex",
        note="Notes, 16 February 2017.", status="Notes as kept in the repository."),
    "carcassi-boosts": dict(
        tag="GCB", entry=ENTRY, authors="G. Carcassi",
        title="Notes on Galilean and Lorentz Transformations in Phase Space",
        year=2017, url="https://github.com/brentharts/physics/blob/master/Notes/GalileanLorentzTransformationInPhaseSpace.tex",
        note="Notes, 18 March 2017; the extended-phase-space part is marked TODO in the source.",
        status="Notes as kept in the repository."),
    "carcassi-field": dict(
        tag="GCF", entry=ENTRY, authors="G. Carcassi",
        title="Notes on Field Theory",
        year=2020, url="https://github.com/brentharts/physics/tree/master/2015FieldTheory",
        note="Notes, last revised 4 August 2020.", status="Notes as kept in the repository."),
    "carcassi-fluid": dict(
        tag="GCQ", entry=ENTRY, authors="G. Carcassi",
        title="Fluid Dynamics Quantum Notes",
        year=2018, url="https://github.com/brentharts/physics/tree/master/2018FluidDynamicsQuantumNotes",
        note="Notes, 12 December 2018.", status="Notes as kept in the repository."),
    "carcassi-reverse-physics": dict(
        tag="GCR", entry=ENTRY, authors="G. Carcassi and C. A. Aidala",
        title="Reverse Physics: From Laws to Physical Assumptions",
        year=2021, url="https://arxiv.org/abs/2111.09107", doi="10.1007/s10701-022-00555-z",
        note="Foundations of Physics; arXiv:2111.09107.", status="Published."),
}

# works cited in the tiny edition of the derivation that the graph ties to (see models/carcassi.py)
REFERENCES.update({
    "kiefer-time": dict(
        tag="KCT", entry=ENTRY, authors="C. Kiefer, L. Chataignier and M. Tyagi",
        title="Time and its arrow from quantum geometrodynamics?",
        year=2024, url="https://arxiv.org/abs/2407.01727", doi="10.1088/1742-6596/2883/1/012008",
        note="arXiv:2407.01727. Classical time and an arrow from the Wheeler-DeWitt equation, with the arrow as growing "
             "entanglement and a boundary condition of zero initial entanglement; presented as tentative.",
        status="Cited in the tiny edition of the derivation; no equation of the graph."),
    "eroshenko-warp": dict(
        tag="Ero", entry=ENTRY, authors="Yu. N. Eroshenko",
        title="Escape from a black hole with spherical warp drive",
        year=2022, url="https://arxiv.org/abs/2210.17468", doi="10.1142/S0217751X23500161",
        note="arXiv:2210.17468. A warp-drive layer crossing the horizon outwards; requires matter violating the energy "
             "conditions; the escape of information is called highly hypothetical.",
        status="Cited in the tiny edition of the derivation, as a proposal about information."),
    "banks-observers": dict(
        tag="Ban", entry=ENTRY, authors="T. Banks",
        title="Physics, Philosophy, Observers and Multiverses",
        year=2024, url="https://arxiv.org/abs/2411.05893",
        note="arXiv:2411.05893. A finite detector accesses exponentially fewer states than the region it probes, so some "
             "quantum-gravity models are untestable.",
        status="Cited in the tiny edition of the derivation."),
})

# the Hartshorn-Romanov works tied to the graph in Appendix C of the concise paper (see models/carcassi.py)
REFERENCES.update({
    "hr-gauging-monotile": dict(
        tag="HRG", entry="spectre-chair44", authors="B. Hartshorn and T. Romanov",
        title="Gauging the Monotile: Cone-Point Registers, a Gauss Law, and Boundary Bounds on Entanglement",
        year=2026, url="https://ai.vixra.org/abs/2611.0076",
        note="viXra:2611.0076, version of 2 December 2026 (the PDF read here); the listing of the fork gives the title "
             "'Gauging the Monotile: Cone-Point Registers, Skein Levels, Phason Ribbons, Chirality, and Area Bounds'. "
             "Every result carries a label (Exact, Numeric, Negative, Definition, Argument); the paper says it does not derive the Einstein equations.",
        status="Not peer reviewed; read from the PDF, the abstract page could not be fetched."),
    "hartshorn-hopf-trees": dict(
        tag="HHT", entry="spectre-chair44", authors="B. Hartshorn",
        title="From Horned Spheres to Hopf Trees: Linking Graphs, Mobius Invariants, and Coxeter Reflection Families",
        year=2026, url="https://ai.vixra.org/abs/2611.0040",
        note="viXra:2611.0040. Cited by title only: the page could not be read, and nothing of its content is used.",
        status="Not peer reviewed; not read."),
    "hartshorn-bit-threads": dict(
        tag="HBT", entry="spectre-chair44", authors="B. Hartshorn",
        title="Holographic Bit Threads on Aperiodic Joints: A Geometric Origin for the Area Law",
        year=2025, url="https://doi.org/10.20944/preprints202601.1726.v1", doi="10.20944/preprints202601.1726.v1",
        note="Preprints.org, preprints202601.1726.v1. A speculative framework in which the area law is proposed to follow from "
             "bit threads on the joints of an aperiodic tiling; its claims are not separated from its hypotheses.",
        status="Not peer reviewed; abstract page read, not checked."),
})

REPOSITORY = {
    "authors": "Gabriele Carcassi and co-authors, collected by brentharts", "tag": "physics",
    "title": "physics: the papers and notes of Gabriele Carcassi",
    "year": 2026, "repo": "brentharts/physics", "url": "https://github.com/brentharts/physics",
    "note": "The repository whose unified book this knowledge base extends. Chapters and notes are cited individually.",
}
