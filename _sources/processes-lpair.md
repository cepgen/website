(lpair)=

# LPAIR’s $\ggll$

The $pp \rightarrow p^{(\ast)}(\ggll)p^{(\ast)}$ process was first described and implemented in the early 1990s as a Fortran code: `LPAIR` {cite}`Baranov:1991yq`, building on the formalism developed by J. Vermaseren for two-photon processes at high-energy $e^+e^-$, $ep$, and $pp$ colliders {cite}`Vermaseren:1982cz`.
Its main strength lies in a numerically stable treatment of a strongly peaked integrand, dominated by quasi-real photons, while retaining the full kinematics of the virtual photons exchanged.

In CepGen, it can be reached through the [`lpair`](/raw-modules.md#proclpair) process, implemented in the [`LPAIR`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/LPAIR.cpp) object.
It allows to compute the cross-section and generate events for the $\ggll$ process for ee, ep, and pp collisions.
All charged fermions may be produced, as from version 1.2.0, and asymmetric beams (e.g. ep, or pPb) are supported since version 1.2.2.

Its distributions are continuously [validated](/processes-comparisons.md) against the other $\ggll$ implementations of CepGen, for pp, ep, and heavy ion collisions.

```{validation} comparison_dilepton_kt_
:collapsed:
:title: Comparison with the kT-factorised pptoff process (pp, 14 TeV)
```

## Matrix element

Contrarily to the equivalent photon approximation, or to the [factorised processes](/processes-factorised.md) where the photon emission is described through a flux, `LPAIR` computes the full $2\to4$ matrix element of the $p_1 p_2 \rightarrow p_3 p_5 \ell^+\ell^-$ process, with its exact dependence on the two photon virtualities $t_1 = (p_1-p_3)^2$ and $t_2 = (p_2-p_5)^2$, and on both the transverse and longitudinal photon polarisation states.

The interface between each beam particle and the photon it emits is fully described by a hadronic tensor.
As current conservation and Lorentz invariance only leave two independent structures in this tensor, the coupling of each beam to the central system can be parameterised by two scalar functions of $t_i$ (and, in the dissociative case, of the remnant mass).
The squared matrix element then takes the bilinear form

```{math}
|\mathcal M|^2 = \frac{1}{4\,b\,t_1 t_2}\sum_{i,j=1}^2 u_i\, T_{ij}\, v_j,
```

where $u = (u_1, u_2)$ and $v = (v_1, v_2)$ collect the two "structure functions" of the positive- and negative-$z$ beams, $T$ is a $2\times2$ matrix of Lorentz invariants built from the photons and leptons four-momenta, and $b$ is a kinematic factor depending on the virtualities and the lepton emission angle in the two-photon system.
This decomposition allows to treat all kinematic regimes within the same expression, through the choice of the beam vectors:

- for an elastic emission, $u = Z^2(F_M, F_E)$, with $F_E$ and $F_M$ the [electric and magnetic form factors](/raw-modules.md#formfac) evaluated at $Q^2=-t_i$, and $Z$ the beam particle charge (for coherent emissions from a heavy ion) ;
- for an inelastic emission, $u = (-2F_1/Q^2, \xbj F_2/Q^2)$, with $F_{1,2}(\xbj, Q^2)$ one of the [proton structure functions parameterisations](/structure-functions.md), and $\xbj$ computed from $Q^2$ and the remnant mass $M_X$.

The production of a quark-antiquark pair is obtained from the lepton case through a $N_c Q_f^4$ factor applied on the squared amplitude, as no strong coupling enters the colour-singlet initial state at the leading order.

## Phase space and integration variables

In the elastic case, the $2\to4$ phase space is described by seven variables, chosen in such a way that the strongest peaks of the integrand are absorbed in their definition:

| Variable              | Physical meaning                                                                                   | Sampling                                     |
| --------------------- | -------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| $t_1$, $t_2$          | virtualities of the two photons                                                                    | logarithmic, between their analytical limits |
| $s_2$                 | squared invariant mass of the system recoiling against the first scattered beam particle           | logarithmic                                  |
| $w_4$                 | squared invariant mass of the two-photon (dilepton) system                                         | logarithmic, within the `invmass` cuts       |
| $\theta_4$            | polar angle of the two-photon system                                                               | linear                                       |
| $\phi_6^{\rm CM}$     | azimuthal angle of the first lepton, in the two-photon centre-of-mass frame                        | linear                                       |
| $\cos\theta_6^{\rm CM}$ | polar angle of the first lepton, in the two-photon centre-of-mass frame                          | mapped onto the lepton propagators (see below) |

For each dissociated beam, the squared remnant mass $M_X^2$ (or $M_Y^2$) is added as an extra dimension, also sampled logarithmically within the `mx` cuts.
The overall azimuthal orientation of the event is not integrated over, as the cross section does not depend on it: a random rotation of all particles around the beam axis is applied at the event generation stage.

## Numerical treatment of the integrand

The two-photon cross section is dominated by photons emitted at very small virtualities, and by leptons emitted close to the photons direction, leading to an integrand spanning several orders of magnitude over the phase space.
Instead of relying on the adaptive integration algorithm only, `LPAIR` absorbs these peaks analytically through its choice of variables:

- **Photon propagators.**
  The $1/t_i$ behaviour of the two photon propagators is flattened by sampling the virtualities uniformly in $\log|t_i|$, i.e. $|t_i| = |t_i|^{\rm min}\left(|t_i|^{\rm max}/|t_i|^{\rm min}\right)^{u}$ for $u\in[0,1]$, the Jacobian $|t_i|\log\left(|t_i|^{\rm max}/|t_i|^{\rm min}\right)$ cancelling the propagator.
  The integration boundaries are computed analytically for each phase space point, from the kinematics of the beam particles and of the outgoing systems {cite}`Vermaseren:1982cz`, ensuring that no integration point is wasted outside the physical region.
  The same logarithmic mapping is applied to $s_2$, to the two-photon mass $w_4$, and to the remnant masses.
- **Lepton propagators.**
  In the two-photon frame, the product of the $t$- and $u$-channel lepton propagators behaves as $1/[(a-b\cos\theta_6^{\rm CM})(a+b\cos\theta_6^{\rm CM})]$, with
  ```{math}
  a = \frac{1}{2}\left(w_4-t_1-t_2\right),\quad
  b = \frac{1}{2}\sqrt{\left[\left(w_4-t_1-t_2\right)^2-4t_1t_2\right]\left(1-\frac{4m_\ell^2}{w_4}\right)}.
  ```
  As $b\to a$ for light leptons and quasi-real photons, this product is strongly peaked in the forward and backward directions.
  The lepton polar angle is therefore generated as
  ```{math}
  \cos\theta_6^{\rm CM} = \frac{a}{b}\frac{\beta-1}{\beta+1},\quad\text{with}\quad \beta = \left(\frac{a+b}{a-b}\right)^{x_6},~x_6\in[-1,1],
  ```
  for which the Jacobian, proportional to $(a-b\cos\theta_6^{\rm CM})(a+b\cos\theta_6^{\rm CM})$, exactly compensates the two propagators.
- **Numerical cancellations.**
  All kinematic quantities entering the matrix element are expressed in terms of Lorentz invariants and of a few Gram determinants, written in a form avoiding large cancellations.
  For instance, the quantities $1\pm\cos\theta$ entering the boosts are never computed by a direct subtraction: the smallest of the two is obtained from $\sin^2\theta/(1\mp\cos\theta)$, preserving the numerical precision for particles emitted very close to the beam axis.

With this choice of variables, the remaining integrand is smooth enough to be efficiently handled by the [VEGAS algorithm](/integrators.md), which further adapts its grid to the residual structures (e.g. the steep fall of the elastic form factors, or the resonances of the structure functions in the dissociative case).

## Process-specific options

Along with the [common process parameters](/processes.md), the following attributes can be steered in the `processParameters` block:

- `pair` (integer/PDG): PDG identifier of the charged fermion pair to be produced (default: `PDG.muon`). Leptons and quarks are supported ;
- `symmetrise` (bool): in the single-dissociative regimes, symmetrise the outgoing system along the $z$-axis. The generator-level cross section is then doubled, and the event kinematics is randomly mirrored ;
- `randomiseCharge` (bool): randomise the charge of the two outgoing fermions (enabled by default) ;
- `randomGenerator` ({cepgen}`cepgen::ParametersList`): random number generator used for the event-level randomisations listed above.

For instance, the following steering card generates single-dissociative $\gg{\mu^+\mu^-}$ events at 13 TeV, with central dimuon cuts typical of the LHC experiments:

```python
import Config.Core as cepgen
from Config.PDG_cfi import PDG

process = cepgen.Module('lpair',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.InelasticElastic,
        pair = PDG.muon,
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        pz = (6500., 6500.),
        structureFunctions = cepgen.StructureFunctions.suriYennie,
    ),
    outKinematics = cepgen.Parameters(
        pt = (25.,),
        eta = (-2.5, 2.5),
        mx = (1.07, 1000.),
    ),
)
```

Additional examples are provided for [ee](https://github.com/cepgen/cepgen/blob/main/Cards/lpair_ee_cfg.py), [ep](https://github.com/cepgen/cepgen/blob/main/Cards/lpair_ep_cfg.py), [PbPb](https://github.com/cepgen/cepgen/blob/main/Cards/lpair_pbpb_cfg.py), and [$t\bar t$](https://github.com/cepgen/cepgen/blob/main/Cards/lpair_ttbar_cfg.py) productions.
This process can also be steered through the original `LPAIR` [steering cards format](/cards-lpair.md).
