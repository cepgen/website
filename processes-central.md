# Factorised processes: catalogue

This page lists the [factorised processes](/processes-factorised.md) natively provided by CepGen, describing the production of a pair of particles, or of a single resonance, from two colourless initiators: photons, and, for quark pairs, gluons or pomerons.
As all of them are built on the same formalism, they can be run with either collinear or $\kt$-dependent incoming partons, and with any of the parton fluxes listed there: only their central matrix element and the content of their central system are described below.
The processes built through the [MadGraph5_aMC@NLO interface](/processes-madgraph.md) are also factorised processes, sharing the same steering.

| Process                                | Name                                        | Central system                                    | Default matrix element |
| -------------------------------------- | ------------------------------------------- | ------------------------------------------------- | ---------------------- |
| [$\ggff$](#ggff-process)               | [`pptoff`](/raw-modules.md#procpptoff)      | charged leptons, quarks, or any charged fermion (quarks also from gluons or pomerons) | off-shell     |
| [$\gg{S^+S^-}$](#ggss-process)         | [`pptoss`](/raw-modules.md#procpptoss)      | charged scalars                                   | off-shell              |
| [$\ggww$](#ggww-process)               | [`pptoww`](/raw-modules.md#procpptoww)      | $W^+W^-$                                          | helicity amplitudes    |
| [$\gg{ZZ}$](#ggzz-process)             | [`pptozz`](/raw-modules.md#procpptozz)      | $ZZ$ (anomalous couplings only)                   | helicity amplitudes    |
| [$\gg{\gamma Z}$](#gggz-process)       | [`pptogz`](/raw-modules.md#procpptogz)      | $\gamma Z$ (anomalous couplings only)             | helicity amplitudes    |
| [$\gg{\gamma\gamma}$](#gggg-process)   | [`pptopp`](/raw-modules.md#procpptopp)      | $\gamma\gamma$ (light-by-light scattering)        | helicity amplitudes    |
| [$\gg{S}$](#ggs-process)               | [`pptos`](/raw-modules.md#procpptos)        | single neutral (pseudo)scalar, e.g. a Higgs boson | off-shell              |

For the production of lepton pairs, the full $2\to4$ matrix element of the [LPAIR process](/processes-lpair.md), which does not rely on any factorisation, may also be used.
Any other factorised process may also be defined by the user, either in C++, or directly [in Python](/processes-devel.md#python-interface) for a quick prototyping, as illustrated with the on-shell $\ggll$ example process provided along with CepGen.

## Matrix element computation methods

All the pair production processes share the same `method` (integer) parameter to select the definition of the central matrix element:

- `0`: **on-shell** amplitude, evaluated for real incoming photons from the partonic Mandelstam variables $\hat s$, $\hat t$, and $\hat u$. It can be used in both factorisation schemes, the parton transverse momenta being only accounted for in the kinematics ;
- `1`: **off-shell** amplitude, accounting for the photons virtualities and transverse momenta in the matrix element itself. It is only defined for $\kt$-factorised partons ;
- `2`: **[helicity amplitudes](/helicity-amplitudes.md)**, in which the squared matrix element is built from the amplitudes of all incoming photons and outgoing particles polarisation states, computed by an interchangeable physics model (e.g. standard model, or anomalous couplings). It is the only method supporting central systems made of two particles of different masses.

The contributions of the various photon polarisation states in the off-shell matrix element can be weighted through the `offShellParameters` block, with its `termLL` (fully longitudinal), `termLT` (cross-polarisation), `termTT` (fully transverse), and `termtt` (transverse azimuthal correlation) relative weights, along with the `mat1` and `mat2` weights of the two diagrams in which the first or the second incoming parton splits into the pair.

(ggff-process)=

## $\ggff$ process

The photon transverse momentum-dependant description of this process was previously developed in `PPtoLL`, and described in {cite}`daSilveira:2014jla`.
Since it now also supports the quark-antiquark production (thus all charged fermions), it is defined as the [`pptoff`](/raw-modules.md#procpptoff) process in CepGen, implemented in the [`ColourlessColourless2FF`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/ColourlessColourless2FF.cpp) object.

For quark pairs, a sum over the final state colours is applied on the photon-induced matrix element.
The gluon-induced production of a quark pair is also handled when gluon fluxes are used (e.g. the `KMR` unintegrated gluon density, through the `ProtonFlux.GluonKMR` shortcut), the $4\pi\alpha_S/2$ coupling of each gluon replacing the electromagnetic one.

(pomeron-induced-ff)=

### Pomeron-induced quark pairs

```{versionadded} 1.4.0
```

Quark pairs may also be produced from the exchange of one or two pomerons, i.e. through the $\gamma\Pom\to q\bar q$ and $\Pom\Pom\to q\bar q$ subprocesses, by using the [$\kt$-dependent pomeron flux](processes-factorised.md#pomeron-flux) on one or both beams.
Following the Donnachie-Landshoff picture {cite}`Donnachie:1987gu`, the pomeron is treated as a $C=+1$, isoscalar, photon-like object coupling to each quark through an effective squared coupling $\beta_{\Pom}^2$, provided by the flux itself:

- these modes are only defined for the off-shell matrix element (`method = 1`), and for quark pairs. As for photon-photon collisions, the final state colours are summed over ;
- in the photon-pomeron case, only the diagram in which the photon splits into the quark pair is kept, the pomeron being exchanged between the other beam and one of the quarks. As a $C=+1$ object, the pomeron couples with the same sign to the quark and to the antiquark, contrarily to a photon in the $\gamma\gamma$ case. The `mat1` and `mat2` weights are summed into this single diagram ;
- a form factor $\left[\mu_0^2/(\mu_0^2+q^2)\right]^{p}$ is applied to the squared pomeron-quark coupling, with $q^2$ the virtuality of the least off-shell internal quark line, and $\mu_0$ and $p$ the `mu0` and `formFactorPower` parameters of the flux. It is applied once per incoming pomeron, as a global factor, preserving the cancellation between the two diagrams on which the $\kt$-factorised matrix element relies.

For instance, the photon-pomeron production of a $c\bar c$ pair at 13 TeV can be generated with:

```python
import Config.Core as cepgen
import Config.ktProcess_cfi as kt
from Config.PDG_cfi import PDG

process = kt.process.clone('pptoff',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.ElasticElastic,
        pair = PDG.charm,
        method = 1,  # only the off-shell matrix element is defined for pomeron-initiated modes
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        pz = (6500., 6500.),
        partonFluxes = (kt.ProtonFlux.PhotonElasticBudnev, kt.ProtonFlux.PomeronElastic),
    ),
    outKinematics = kt.process.outKinematics.clone(
        pt = (3., 500.),
        qt = (0., 50.),
        eta = (-2.5, 2.5),
    ),
)
```

With the `symmetrise` option of [factorised processes](/processes-factorised.md#common-options) enabled, the two photon-pomeron and pomeron-photon orientations are both accounted for, and randomly mirrored at the event generation stage.
The pomeron-pomeron production is obtained with a `(kt.ProtonFlux.PomeronElastic, kt.ProtonFlux.PomeronElastic)` pair of fluxes.
The full steering card is [also provided](https://github.com/cepgen/cepgen/blob/main/Cards/pptoqq_pomeron_cfg.py).

```{validation} comparison_qq_pomeron_kt_
:no-chi2:
:collapsed:
:title: Validation: photon-photon, photon-pomeron, and pomeron-pomeron quark pair productions
```

### Process-specific options

- `method` (integer): one of the [matrix element computation methods](#matrix-element-computation-methods) listed above (default: `1`) ;
- `pair` (integer/PDG): PDG identifier of the fermion pair to be produced in the final state. It can take the following values:
    - `PDG.electron := 11`: $e^+e^-$ pair production
    - `PDG.muon := 13`: $\mu^+\mu^-$ pair production
    - `PDG.tau := 15`: $\tau^+\tau^-$ pair production
    - `PDG.down`, `PDG.up`, `PDG.strange`, `PDG.charm`, `PDG.bottom`, `PDG.top` (or equivalently `1-6`): quark pair production.

  Any other charged fermion [registered in the PDG library](/cards-python.md#pdg-block) may also be used, e.g. for the [production of a chargino pair](https://github.com/cepgen/cepgen/blob/main/Cards/pptocharginos_cfg.py).
- `model` ({cepgen}`cepgen::ParametersList`): [helicity amplitudes modelling](/helicity-amplitudes.md#available-models), only used for `method = 2` (default: `fermionQED`).

(ggss-process)=

## $\gg{S^+S^-}$ process

```{versionadded} 1.4.0
```

The two-photon production of a pair of charged scalars, e.g. the sleptons expected in supersymmetric extensions of the standard model, is implemented as the [`pptoss`](/raw-modules.md#procpptoss) process, in the [`PhotonPhoton2SS`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2SS.cpp) object.

The scalar particle has to be charged, massive, and [registered in the PDG library](/cards-python.md#pdg-block), for instance:

```python
import Config.Core as cepgen
import Config.ktProcess_cfi as kt
from Config.PDG_cfi import PDG, registerParticle

registerParticle(2000013, 'smuon_R', mass=100., charge=1., colour=0, spin=0.)

process = kt.process.clone('pptoss',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.ElasticElastic,
        pair = PDG.smuon_R,
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 14.e3,
    ),
)
```

Its distributions are [validated](/processes-comparisons.md#validation-scalar-pairs) against the same process generated through the MadGraph5_aMC@NLO interface.

```{validation} comparison_slepton_kt_
:collapsed:
:title: Validation: comparison with MadGraph5_aMC@NLO
```

### Process-specific options

- `method` (integer): as for the $\ggff$ process described above ;
- `pair` (integer/PDG): PDG identifier of the scalar pair to be produced in the final state ;
- `model` ({cepgen}`cepgen::ParametersList`): [helicity amplitudes modelling](/helicity-amplitudes.md#available-models), only used for `method = 2` (default: `scalarQED`).

(ggww-process)=

## $\ggww$ process

The two-photon production of gauge boson pairs process, i.e. $pp \rightarrow p^{(\ast)}(\ggww)p^{(\ast)}$, is implemented as the [`pptoww`](/raw-modules.md#procpptoww) process, in the [`PhotonPhoton2WW`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2WW.cpp) object, featuring the on-shell and off-shell matrix elements reviewed in {cite}`Luszczak:2018ntp`.

### Process-specific options

- `method` (integer): switch between the two matrix element definitions:
    - `0`: on-shell amplitude {cite}`Denner:1995jv`,
    - `2`: off-shell amplitude {cite}`Nachtmann:2005en,Nachtmann:2005ep`, computed from the [helicity amplitudes](/helicity-amplitudes.md) (default value).
- `model` ({cepgen}`cepgen::ParametersList`): [helicity amplitudes modelling](/helicity-amplitudes.md#available-models) to be used, only for the latter method (default is `standardModel`, other models allowing to study anomalous couplings) ;
- `polarisationStates` (int): switch between all combinations of polarisation states to be included in the matrix element. It can take the following values:
    - `0`: all contributions,
    - `1`: longitudinal-longitudinal,
    - `2`: longitudinal-transverse,
    - `3`: transverse-longitudinal,
    - `4`: transverse-transverse.

  Alternatively, a parameters block may be used to specify the list of polarisations (`-1`, `0`, and `1`) for each of the two bosons, through its `W1` and `W2` attributes (see [this example](/helicity-amplitudes.md#polarisation-states)).

```{important}
Prior to version 1.4.0, the off-shell amplitude was selected with `method = 1`.
This value is still properly parsed for legacy configurations, but we encourage you to update your scripts accordingly.
```

Example steering cards are provided for the [$\kt$-factorised](https://github.com/cepgen/cepgen/blob/main/Cards/pptoww_cfg.py), and [collinear](https://github.com/cepgen/cepgen/blob/main/Cards/pptoww_coll_cfg.py) cases.

(ggzz-process)=

## $\gg{ZZ}$ process

```{versionadded} 1.4.0
```

As this process is forbidden at tree level in the standard model, the [`pptozz`](/raw-modules.md#procpptozz) process, implemented in the [`PhotonPhoton2ZZ`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2ZZ.cpp) object, only accounts for the contribution of anomalous quartic gauge couplings.
Its matrix element is always computed from the [helicity amplitudes](/helicity-amplitudes.md), and full steering cards are provided for the study of [anomalous couplings](/helicity-amplitudes.md#anomalous-quartic-gauge-couplings).

### Process-specific options

- `model` ({cepgen}`cepgen::ParametersList`): [helicity amplitudes modelling](/helicity-amplitudes.md#available-models) to be used (default, and only model currently provided, is `dim6EFTzz`) ;
- `polarisationStates`: as for the $\ggww$ process described above.

(gggz-process)=

## $\gg{\gamma Z}$ process

```{versionadded} 1.5.0
```

The [`pptogz`](/raw-modules.md#procpptogz) process, implemented in the [`PhotonPhoton2PhotonZ`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2PhotonZ.cpp) object, describes the production of a photon and a $Z$ boson through an anomalous $\gamma\gamma\gamma Z$ coupling {cite}`Baldenegro:2017aqt`.
Only this anomalous contribution is accounted for, without the loop-induced standard model one.

Its matrix element is always computed from the [helicity amplitudes](/helicity-amplitudes.md), for either $\kt$-dependent or collinear photons, using the [`dim8EFTaz` model](/helicity-amplitudes.md#anomalous-aaaz-coupling).
As the two couplings of this model are set to 0 by default, **at least one of them has to be specified** to obtain a non-zero cross section.

For instance, for its elastic production in pp collisions at 13.6 TeV:

```python
import Config.Core as cepgen
import Config.ktProcess_cfi as kt
from Config.PDG_cfi import PDG

process = kt.process.clone('pptogz',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.ElasticElastic,
        model = cepgen.Module('dim8EFTaz',
            zeta = 1.e-13,  # in GeV^-4
        ),
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 13.6e3,
    ),
    outKinematics = kt.process.outKinematics.clone(
        qt = (0., 2.),
        pt = (50.,),
        invmass = (300., 2000.),
        ptdiff = (0., 4000.),
    ),
)
```

```{validation} comparison_gammaz_
:collapsed:
:title: Validation: kt-dependent and collinear photons, for various beams
```

### Process-specific options

- `model` ({cepgen}`cepgen::ParametersList`): [helicity amplitudes modelling](/helicity-amplitudes.md#available-models) to be used (default, and only model currently provided, is `dim8EFTaz`) ;
- `polarisationStates` ({cepgen}`cepgen::ParametersList`): list of polarisations (`-1`, `0`, and `1`) of the $Z$ boson to be accounted for, through its `W2` attribute (default: all of them). For instance, `cepgen.Parameters(W2 = [0])` only selects the longitudinal $Z$ bosons. The two transverse states of the photon are always included, and the integer modes of the $\ggww$ process are not supported.

(gggg-process)=

## $\gg{\gamma\gamma}$ process (light-by-light scattering)

```{versionadded} 1.5.0
```

The [`pptopp`](/raw-modules.md#procpptopp) process, implemented in the [`PhotonPhoton2PhotonPhoton`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2PhotonPhoton.cpp) object, describes the elastic scattering of two photons, as predicted at one loop in the standard model through the exchange of charged fermions, and $W$ bosons.

Its matrix element is always computed from the [helicity amplitudes](/helicity-amplitudes.md), for either $\kt$-dependent or collinear photons, using the [`lightByLight` model](/helicity-amplitudes.md#light-by-light).
The symmetry factor of 1/2 for the two identical outgoing photons is included.

For instance, for its elastic production in pp collisions at 13.6 TeV:

```python
import Config.Core as cepgen
import Config.ktProcess_cfi as kt
from Config.PDG_cfi import PDG

process = kt.process.clone('pptopp',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.ElasticElastic,
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        pz = (6800., 6800.),
    ),
    outKinematics = kt.process.outKinematics.clone(
        qt = (0., 2.),
        pt = (20.,),
        rapidity = (-10., 10.),
        invmass = (100., 2000.),
        ptdiff = (0., 2000.),
    ),
)
```

A [full steering card](https://github.com/cepgen/cepgen/blob/main/Cards/pptopp_cfg.py) is also provided.

For lead-lead collisions at 5.02 TeV per nucleon pair, the beams and phase space definitions become:

```python
inKinematics = cepgen.Parameters(
    heavyIon1 = (208, 82),
    heavyIon2 = (208, 82),
    pz = (2510., 2510.),  # per nucleon
    formFactors = [cepgen.Module('HeavyIonDipole'), cepgen.Module('HeavyIonDipole')],
),
outKinematics = kt.process.outKinematics.clone(
    qt = (0., 0.5),
    pt = (2.5,),
    eta = (-2.37, 2.37),
    invmass = (5., 200.),
),
```

```{important}
The ions form factors [have to be specified](/processes-factorised.md#heavy-ions-form-factors), as the proton ones are used otherwise.
```

```{validation} comparison_lightbylight_
:collapsed:
:title: Validation: kt-dependent and collinear photons, for various beams
```

### Process-specific options

- `model` ({cepgen}`cepgen::ParametersList`): [helicity amplitudes modelling](/helicity-amplitudes.md#available-models) to be used (default, and only model currently provided, is `lightByLight`).

All transverse polarisation states of the outgoing photons are accounted for, and cannot be selected individually.

(ggs-process)=

## $\gg{S}$ process

```{versionadded} 1.5.0
```

The two-photon production of a single neutral scalar, or pseudoscalar resonance $S$, such as the Higgs boson, is implemented as the [`pptos`](/raw-modules.md#procpptos) process, in the [`PhotonPhoton2S`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2S.cpp) object.
Its matrix element is fully determined by the mass $M$ of this resonance, and by its partial width to two photons $\Gamma_{\gamma\gamma}$.
Once averaged over the photons polarisations, it is defined as

```{math}
\overline{\left|\mathcal M\right|^2} = 8\pi~m~\Gamma_{\gamma\gamma}(m),
\quad\text{with}\quad
\Gamma_{\gamma\gamma}(m) = \Gamma_{\gamma\gamma}\left(\frac{m}{M}\right)^3,
```

for a resonance produced with a mass $m$, the latter scaling being expected from an effective dimension-5 coupling to the photons.

Only photon-photon collisions are supported, with two definitions of the matrix element, selected through the `method` parameter:

- `0`: **on-shell**, for unpolarised photons, as defined above ;
- `1`: **off-shell**, for photons linearly polarised along their transverse momenta (default). The matrix element is then multiplied by $2\cos^2\Delta\phi$ for a scalar, or $2\sin^2\Delta\phi$ for a pseudoscalar, with $\Delta\phi$ the azimuthal angle between the two photons. As the average of these factors over $\Delta\phi$ is 1, this mostly affects the shape of the angular and transverse momentum distributions.

For a collinear parton emission, the photons do not carry any transverse momentum, and the on-shell matrix element is always used.

For instance, the elastic production of a standard model Higgs boson at 14 TeV can be generated with:

```python
import Config.Core as cepgen
import Config.ktProcess_cfi as kt
from Config.PDG_cfi import PDG

process = kt.process.clone('pptos',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.ElasticElastic,
        resonance = PDG.higgs,
        partialWidth = 9.28e-6,  # in GeV
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 14.e3,
    ),
    outKinematics = kt.process.outKinematics.clone(
        qt = (0., 50.),
    ),
)
```

The full steering card is [also provided](https://github.com/cepgen/cepgen/blob/main/Cards/pptoh_cfg.py).

Any other resonance can be produced, once [registered in the PDG library](/cards-python.md#pdg-block) as a neutral, massive, spin-0 particle.
For a pseudoscalar with a coupling $g$ to the photons normalised as $\mathcal L = -\frac{g}{4}\,S F_{\mu\nu}\tilde F^{\mu\nu}$ (e.g. an axion-like particle), the partial width is $\Gamma_{\gamma\gamma}=g^2M^3/64\pi$:

```python
from math import pi
from Config.PDG_cfi import PDG, registerParticle

mass, coupling = 100., 1.e-4  # in GeV, and 1/GeV
registerParticle(9000006, 'alp', mass=mass, charge=0., colour=0, spin=0.)

processParameters = cepgen.Parameters(
    mode = cepgen.ProcessMode.ElasticElastic,
    resonance = PDG.alp,
    partialWidth = coupling**2 * mass**3 / (64.*pi),
    cpOdd = True,
)
```

### Mass lineshape

By default, the resonance is produced at its nominal mass.
Its lineshape can be sampled instead, by specifying a `resonanceModel` in the `centralPhaseSpace` parameters block of the process:

```python
centralPhaseSpace = cepgen.Parameters(
    resonanceModel = cepgen.Module('breitWigner'),
    numWidths = 25.,  # half-size of the mass range to be sampled, in number of widths
)
```

The `gaussian`, `crystalBall`, and `doubleCrystalBall` models are also available.
Unless specified through the `width` parameter of the `breitWigner` model, the total width is the one registered in the PDG library.

```{validation} comparison_higgs_
:collapsed:
:title: Validation: comparison with MadGraph5_aMC@NLO
```

### Process-specific options

- `method` (integer): matrix element definition, as described above (default: `1`) ;
- `resonance` (integer/PDG): PDG identifier of the resonance to be produced (default: `PDG.higgs := 25`) ;
- `partialWidth` (float): partial width $\Gamma_{\gamma\gamma}$ of the resonance to two photons, in GeV (default: $9.28\times 10^{-6}$, for a standard model Higgs boson) ;
- `branchingRatio` (float): branching ratio of the resonance to two photons (default: $2.27\times 10^{-3}$). It is only used if `partialWidth` is negative, to compute it from the total width registered in the PDG library ;
- `cpOdd` (bool): is the resonance a pseudoscalar? (disabled by default) ;
- `runningPartialWidth` (bool): scale the partial width with the generated mass, as defined above (enabled by default). If disabled, the squared matrix element is kept constant, at its nominal mass value $8\pi M\Gamma_{\gamma\gamma}$. This has no effect if the resonance is produced at its nominal mass.
