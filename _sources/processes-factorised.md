(factorised-processes)=

# Factorised processes: formalism

This page describes the different techniques used to simplify the computation of a central exclusive process through the factorisation of its total matrix element into sub-blocks:

- a parton-from-beam particle flux, encompassing all kinematic features of a "physical" emission, possibly leaving the beam particle on-shell (i.e. surviving the emission), or in a diffractive state (possibly dissociating into a hadronic jet) ;
- a parton-parton matrix element, e.g. a $\gamma\gamma\to X$ process, much easier to compute than the full beam-beam interaction $S$-matrix.

CepGen gives the user a relative freedom in its implementation of factorised, two-parton level processes.
Two main parton emission types (and central matrix element definitions) are indeed handled:

- a standard, collinear parton emission, with a $x$ (inelasticity) and $Q^2$ squared momentum transfer dependence, implying a full momentum transfer along the beam direction (conventionally, the $z$-axis) ; this technique is used in many other Monte Carlo generators for the simulation of CEPs ;
- a parton $\kt$-dependent emission, also involving a dependence in the transverse parton virtuality, $\kt$, involving a broader definition of the phase space (i.e. more time-consuming, but more precise).

All the processes described in [the factorised processes catalogue](/processes-central.md) are built on top of this machinery, and can be run in both factorisation schemes.
To be considered as a valid factorised process implementation in CepGen, a user class is required to derivate from a {cepgen}`cepgen::proc::FactorisedProcess` base class, with a few required user-overriden methods.
See [this page](processes-devel.md#c-interface) for a detailed description of these methods.

## Phase space construction

```{versionchanged} 1.4.0
The phase space of factorised processes is built from interchangeable building blocks, replacing the former `PhaseSpaceGenerator` object.
```

The phase space of a factorised process is assembled from three independent blocks, each of them registering its own integration variables:

1. one **parton sampler** per incoming beam ({cepgen}`cepgen::proc::PartonSampler`), owning the parton flux of this beam, and generating the transverse kinematics of the emitted parton ;
2. one **central phase space mapper** ({cepgen}`cepgen::proc::CentralPhaseSpace`), building the four-momenta of the central particles from the two-parton system transverse momentum ;
3. for each dissociated beam whose flux is differential in the remnant mass, the **squared remnant mass** $M_X^2$ (or $M_Y^2$), sampled within the `mx` cuts.

The longitudinal momentum fractions carried by the two partons are not integrated over: they are deduced from the central system, once built, as

```{math}
x_{1,2} = \frac{1}{\sqrt s}\sum_{i\in\text{central}} m_{{\rm T},i}\,e^{\pm y_i},
```

with $m_{{\rm T},i}$ and $y_i$ the transverse mass and rapidity (in the two-beam centre-of-mass frame) of each central particle.
The two fluxes are then evaluated at these values, and the outgoing beam particles (or remnants) kinematics deduced by four-momentum conservation.
Asymmetric beam configurations (e.g. ep, or pPb) are generated in the two-beam centre-of-mass frame, and boosted back to the laboratory frame at the event generation stage.

The following central phase space mappers are currently provided, and automatically chosen from the central system multiplicity:

- `2to2`, for the production of two central particles, described by their two rapidities $y_{1,2}$, and by the norm (sampled logarithmically) and azimuthal angle of the difference of their transverse momenta, $\mathbf p_{{\rm T},1}-\mathbf p_{{\rm T},2}$ ;
- `2to1`, for the production of a single resonance, described by its rapidity and, for a non-zero width, its mass, sampled from the inverse cumulative distribution of a lineshape model (`resonanceModel` parameter).

These can be further steered through the `centralPhaseSpace` parameters block of the process (see [the list of mappers](/raw-modules.md#centralps)).

## Collinear parton emission

In this approximation, the incoming partons do not carry any primordial transverse momentum, and the beam-level cross section is obtained through the convolution of the on-shell $\gamma\gamma\to X$ matrix element with two parton fluxes:

```{math}
\mathrm d\sigma = \int \mathrm dx_1~f_{\gamma/p}(x_1) \int \mathrm dx_2~f_{\gamma/p}(x_2) ~ \mathrm d\hat\sigma_{\gamma\gamma\to X}(x_1x_2s).
```

For the fluxes still differential in the photon virtuality (e.g. the equivalent photon approximation for a given form factors modelling), the parton sampler integrates over each virtuality $Q^2_{1,2}$, logarithmically within the `q2` cuts of the incoming kinematics.
Other fluxes are already integrated over this virtuality (e.g. the PDF-based ones): it is then not part of the phase space, and the parton is considered as real, with $Q^2=0$.
These are evaluated at a [fixed factorisation scale](#factorisation-scale).

It can be requested for any factorised process by setting its `partonsGenerator` parameter to `coll` (instead of `kt`, its default value), or its `ktFactorised` boolean to `False` in the Python steering cards.
The easiest is however to clone the template process provided in the `Config.collinearProcess_cfi` fragment:

```python
import Config.Core as cepgen
import Config.collinearProcess_cfi as coll
from Config.PDG_cfi import PDG

process = coll.process.clone('pptoff',
    processParameters = cepgen.Parameters(
        pair = PDG.muon,
        method = 0,  # on-shell matrix element
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        pz = (6500., 6500.),
        partonFluxes = (coll.ProtonFlux.PhotonElastic, coll.ProtonFlux.PhotonElastic),
    ),
    outKinematics = coll.process.outKinematics.clone(
        pt = (25.,),
        eta = (-2.5, 2.5),
    ),
)
```

## $\kt$-factorised processes

The $\kt$ factorisation, described in detail in {cite}`daSilveira:2014jla` through the $\ggff$ process, allows to provide a "physical" modelling of this $\kt$ dependence, commonly introduced as a simple gaussian smearing, e.g. in Pythia 8 (see the [`BeamRemnants:primordialKT`](https://pythia.org/latest-manual/BeamRemnants.html) flag).

For instance, a $pp\to p^{(\ast)}(\ggx)p^{(\ast)}$ matrix element can be factorised through the following formalism:

```{math}
\mathrm d\sigma = \int \frac{\mathrm d^2{\mathbf q_{\mathrm T}^2}_1}{\pi {\mathbf q_{\mathrm T}^2}_1}
                    {\cal F}_{\gamma/p}^{\rm el/inel}(x_1,{\mathbf q_{\mathrm T}^2}_1)
                    \int \frac{\mathrm d^2{\mathbf q_{\mathrm T}^2}_2}{\pi {\mathbf q_{\mathrm T}^2}_2}
                    {\cal F}_{\gamma/p}^{\rm el/inel}(x_2,{\mathbf q_{\mathrm T}^2}_2) ~ \mathrm d\sigma^\ast,
```

where $\mathcal F_{\gamma/p}^{\rm el/inel}(x_i,\vecqt_i)$ are unintegrated parton densities, and $\mathrm d\sigma^\ast$ the hard process factorised out of the total matrix element.

For each beam, the parton sampler integrates over the norm of the parton transverse momentum $|\vecqt|$ (logarithmically by default, within the `qt` cuts), and over its azimuthal angle.
As the two-parton system then carries a non-zero transverse momentum, the central system is not produced back-to-back in the transverse plane, and the outgoing beam particles acquire the corresponding recoil.

Elastic unintegrated photon densities are expressed as functions of the proton electric and magnetic form factors $G_E$ and $G_M$:

```{math}
\mathcal F_{\gamma/p}^{\rm el}(\xi,\vecqt^2) = \frac{\alpha}{\pi}\left[(1-\xi)\left(\frac{\vecqt^2}{\vecqt^2+\xi^2 m_p^2}\right)^2 F_E(Q^2)+\frac{\xi^2}{4}\left(\frac{\vecqt^2}{\vecqt^2+\xi^2 m_p^2}\right) F_M(Q^2)\right].
```

The inelastic contribution further requires both the diffractive state four-momentum norm $M_X$ and a [proton structure functions parameterisation](/structure-functions.md) as an input:

```{math}
\mathcal F_{\gamma/p}^{\rm inel}(\xi,\vecqt^2) = \frac{\alpha}{\pi}\Bigg[(1-\xi)\left(\frac{\vecqt^2}{\vecqt^2+\xi(M_X^2-m_p^2)+\xi^2 m_p^2}\right)^2\frac{F_2(\xbj,Q^2)}{Q^2+M_X^2-m_p^2}+{}\\
  {}+\frac{\xi^2}{4}\frac{1}{\xbj^2} \left(\frac{\vecqt^2}{\vecqt^2+\xi(M_X^2-m_p^2)+\xi^2 m_p^2}\right) \frac{2\xbj F_1(\xbj,Q^2)}{Q^2+M_X^2-m_p^2}\Bigg],
```

with $\xbj = {Q^2}/({Q^2+M_X^2-m_p^2})$ the Bjorken scaling variable.

The template process provided in the `Config.ktProcess_cfi` fragment may be cloned in the same way as its collinear counterpart above.

(parton-fluxes)=

## Parton fluxes

The two fluxes are steered through the `partonFluxes` attribute of the incoming kinematics block, either as a pair of modules (for the positive- and negative-$z$ beams respectively), or as a single one for both beams.
Whenever unspecified, a default modelling is chosen according to the type of beam particle (point-like lepton, proton, or heavy ion), and to the kinematics regime requested:

| Beam and regime         | $\kt$-factorised flux | Collinear flux                                   |
| ----------------------- | --------------------- | ------------------------------------------------ |
| lepton, elastic         | `BudnevElastic`       | `EPAFlux` with point-like fermion form factors   |
| proton, elastic         | `BudnevElastic`       | `EPAFlux` with the beam form factors             |
| proton, dissociative    | `BudnevInelastic`     | `EPAFlux` with inelastic nucleon form factors    |
| heavy ion, elastic      | `ElasticHeavyIon`     | `EPAFlux` with heavy ion dipole form factors     |

(heavy-ions-form-factors)=

````{warning}
For heavy ion beams, the form factors of the ions **have to be specified** in the incoming kinematics block:

```python
inKinematics = cepgen.Parameters(
    heavyIon1 = (208, 82),
    heavyIon2 = (208, 82),
    pz = (2510., 2510.),  # per nucleon
    formFactors = [cepgen.Module('HeavyIonDipole'), cepgen.Module('HeavyIonDipole')],
)
```

The dipole form factors of the proton are otherwise used for both the beams, and their $\kt$-factorised fluxes (including the ones listed above, and in the `HeavyIonFlux` shortcuts).
As they neglect the finite size of the ion, the cross sections are then largely overestimated, e.g. by a factor 4.5 for the production of muon pairs with $p_{\rm T}>4$ GeV and $m_{\mu\mu}>10$ GeV in 5.02 TeV PbPb collisions.
````

```{warning}
The default collinear flux for heavy ions is currently computed for the proton mass, and is not scaled by the squared charge $Z^2$ of the ion: the cross sections obtained with it are not properly normalised.
For heavy ion beams, we recommend the use of a $\kt$-factorised process instead.
```

A few shortcuts are also defined in the `ProtonFlux`, `HeavyIonFlux`, and `ElectronFlux` objects of the `Config.ktProcess_cfi` and `Config.collinearProcess_cfi` fragments (e.g. `ProtonFlux.PhotonElastic`, or `ProtonFlux.PhotonInelasticBudnev`).

(collinear-fluxes)=

### Collinear fluxes

Among [all collinear fluxes handled](/raw-modules.md#collflux), one may quote:

- `EPAFlux`, the equivalent photon approximation, for any of the [form factors modellings](/raw-modules.md#formfac) ;
- `DreesZeppenfeld`, for the elastic photon emission from a proton ;
- `KTIntegrated`, for the numerical integration over $\kt$ of any of the unintegrated fluxes described below ;
- `lhapdf`, `apfel`, and `pythia8`, through their respective add-ons, e.g. for the photon content of the proton in the LUXqed approach ;
- `gammaUPC`, for an interface to the single-beam photon flux of [gamma-UPC](https://www.lpthe.jussieu.fr/~hshao/gammaupc.html).

  ```{versionadded} 1.4.0
  ```

The fluxes already integrated over the remnants' states (e.g. the PDF-based ones) do not require the remnant mass to be integrated by the process: the outgoing remnant then keeps the beam particle mass.

(factorisation-scale)=

#### Factorisation scale

```{versionadded} 1.4.0
```

The fluxes extracted from parton densities are evaluated at a fixed factorisation scale $\mu_F$, steered (in GeV) through their `factorisationScale` parameter, with the $Z$ boson mass (91.1876 GeV) as a default value.
This applies to the `lhapdf`, `apfel`, and `pythia8` collinear fluxes, along with the $\kt$-dependent `tmd` one.
For instance, with the shortcut defined in the `Config.collinearProcess_cfi` fragment:

```python
partonFluxes = coll.ProtonFlux.LHAPDF(
    pdfset = 'LUXqed17_plus_PDF4LHC15_nnlo_100',
    factorisationScale = 50.,  # in GeV
)
```

For `lhapdf` and `apfel`, this scale has to lie within the validity (or evolution) range of the parton densities, the run being aborted otherwise.
A [full steering card](https://github.com/cepgen/cepgen/blob/main/Cards/pptoll_coll_lhapdf_cfg.py) is also provided.

```{note}
The `DreesZeppenfeld` and `KTIntegrated` fluxes are also integrated over the photon virtuality, but do not depend on any factorisation scale.
Conversely, the `Proton2gammaDZ` flavour of the `pythia8` flux remains differential in $Q^2$, and ignores this parameter.
```

### $\kt$-dependent fluxes

[All unintegrated fluxes](/raw-modules.md#ktflux) are steered through the same `partonFluxes` attribute as in the collinear case.
Along with the elastic and inelastic photon emissions from protons described above (`Elastic`, `BudnevElastic`, `Inelastic`, `BudnevInelastic`), one may quote:

- `BudnevElasticLepton`, for the elastic photon emission from a point-like lepton ;
- `ElasticHeavyIon`, `BudnevElasticHeavyIon`, and `KleinElasticHI`, for the coherent photon emission from a heavy ion ;
- `KMR`, for the unintegrated gluon density in the proton, used for the gluon-induced production of quark pairs ;
- `PomeronElastic`, for the [elastic pomeron emission from a proton](#pomeron-flux) ;
- `tmd`, through the `CepGenTMDlib` add-on, for all transverse momentum-dependent parton densities collected in [TMDlib](https://tmdlib.hepforge.org/).

  ```{versionadded} 1.4.0
  ```

  As these are already integrated over the remnants' states, the diffractive mass $M_X$ is not part of the phase space integrated by the process in that case.

  ```{validation} tmd_vs_budnev_
  :collapsed:
  :title: Validation: TMDlib photon densities against the Budnev fluxes
  ```

The distributions obtained with the various elastic photon fluxes, for pp, pPb, PbPb, and ep collisions, are also [continuously compared](/processes-comparisons.md).

(pomeron-flux)=

### Pomeron flux

```{versionadded} 1.4.0
```

The `PomeronElastic` flux (`ProtonFlux.PomeronElastic` shortcut) describes the elastic emission of a pomeron from a proton, in the Donnachie-Landshoff approach {cite}`Donnachie:1987gu`.
For a pomeron carrying a fraction $x$ of the proton momentum and a transverse momentum $\kt$, at a four-momentum transfer $t<0$, it is implemented as

```{math}
\mathcal F_{\Pom/p}(x,\kt^2) = \frac{9\beta_{\Pom}^2}{4\pi^2}\,F_1^2(t)\,x^{2(1-\alpha_{\Pom}(t))}\,\kt^2,
\quad\text{with}\quad
\alpha_{\Pom}(t) = 1+\epsilon+\alpha' t,
```

and $F_1(t)$ the isoscalar Dirac form factor of the proton,

```{math}
F_1(t) = \frac{4m_p^2-2.8\,t}{4m_p^2-t}\left(1-\frac{t}{t_0}\right)^{-2}.
```

Its parameters are:

- `beta2`: squared pomeron-quark coupling $\beta_{\Pom}^2$ (default: 3.5 GeV¯²) ;
- `epsilon`: intercept of the pomeron trajectory, $\alpha_{\Pom}(0)-1$ (default: 0.0808 {cite}`Donnachie:1992ny`) ;
- `alphaPrime`: slope of the pomeron trajectory $\alpha'$ (default: 0.25 GeV¯²) ;
- `formFactorScale`: dipole scale $t_0$ of the proton form factor (default: 0.71 GeV²) ;
- `mu0`: cut-off of the pomeron-quark vertex form factor (default: 1.2 GeV), a negative or null value leading to a point-like vertex ;
- `formFactorPower`: power of this vertex form factor in the squared coupling (default: 2, i.e. a monopole amplitude ; 1 for a softer suppression).

The two latter are only used by the processes in which the pomeron couples to an off-shell quark, as for the [pomeron-induced production of quark pairs](processes-central.md#pomeron-induced-ff).

(common-options)=

## Common options

On top of the [common process parameters](/processes.md), all factorised processes can be steered through the following attributes:

- `partonsGenerator` (string): factorisation scheme for the incoming partons, either `kt` (default) or `coll` ;
- `centralPhaseSpace` ({cepgen}`cepgen::ParametersList`): steering of the central phase space mapper (by default chosen from the central system multiplicity) ;
- `logPartonVirtuality` (bool): sample the parton virtualities (or transverse momenta) logarithmically instead of linearly (enabled by default) ;
- `symmetrise` (bool): in the single-dissociative regimes, or when the two incoming partons differ (e.g. for photon-gluon, or photon-pomeron collisions), symmetrise the outgoing system along the $z$-axis. Both orientations are then accounted for, doubling the generator-level cross section, and the event kinematics, along with the incoming partons identities, is randomly mirrored ;
- `randomiseCharge` (bool): randomise the charges of a particle-antiparticle central system (enabled by default) ;
- `storeAlphas` (bool): store the electromagnetic and strong couplings evaluated at the two-parton mass in the event metadata.
