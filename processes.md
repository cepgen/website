# Processes list

Natively, CepGen provides a collection of predefined, historical processes that can be extended or modified by the user.
This page lists and describes them.

As derivatives of a base {cepgen}`cepgen::proc::Process` object, a few common members and steering parameters are characterising all processes.


For instance, in [the description of all process parameters](/raw-modules.md#proc), one may notice the following parameters are systematically steered from the user:

- `alphaEM` ({cepgen}`cepgen::ParametersList`): one of the interpolation modules for the \$Q\$-dependent electromagnetic coupling evolution (see [the list](/raw-modules.md#alphaem)) ;
- `alphaS` ({cepgen}`cepgen::ParametersList`): one of the interpolation modules for the \$Q\$-dependent strong coupling evolution (see [the list](/raw-modules.md#alphas)) ;
- `survivalFactor` ({cepgen}`cepgen::ParametersList`): one of the [gap survival factor modellings](/survival-factors.md) to be applied to the matrix element (none by default) ;
- `hasEvent` (`bool`): does the process also define an event content that can be generated?
- `kinematics` ({cepgen}`cepgen::ParametersList`): the definition of the phase space to be integrated and for which events will be generated. It is defined in the subsection below ;
- `randomGenerator` ({cepgen}`cepgen::ParametersList`): the modelling for a (potential) random number generator to be used by the process.

````{note}
List of user-steerable parameters for the **definition of event kinematics**
```{toggle}

The `kinematics` parameters block contains the usual parameters to be steered:

- `formFactors` (2-component vector of {cepgen}`cepgen::ParametersList`, for positive-z and negative-z beams respectively): one of the electromagnetic/DIS beam form factors modellings (see [the list](/raw-modules.md#formfac))
- `structureFunctions` ({cepgen}`cepgen::ParametersList`): one of the inelastic beam structure functions modellings (see [the list](/raw-modules.md#strfun))
- `mode` (integer): kinematic regime to generate and the size of the phase space to perform the integration. It can take the following values:
    - {cepgen}`ProcessMode.ElasticElastic <python::Config::ProcessMode_cff::ProcessMode::ElasticElastic>`: elastic emission of photons from the incoming protons (default value if unspecified),
    - {cepgen}`ProcessMode.ElasticInelastic <python::Config::ProcessMode_cff::ProcessMode::ElasticInelastic>` and {cepgen}`ProcessMode.InelasticElastic <python::Config::ProcessMode_cff::ProcessMode::InelasticElastic>`: elastic scattering of one photon and an inelastic/semi-exclusive emission of the other photon, resulting in the excitation/fragmentation of the outgoing proton state,
    - {cepgen}`ProcessMode.InelasticInelastic <python::Config::ProcessMode_cff::ProcessMode::InelasticInelastic>`: both protons fragmented in the final state.

Kinematic cuts are characterised by three parameters collections to be steered:

- `central` ({cepgen}`cepgen::ParametersList`) for central particles cuts
- `initial` ({cepgen}`cepgen::ParametersList`) for initial partons/beam particles cuts
- `remnants` ({cepgen}`cepgen::ParametersList`) for beam particles remnants (after the hard interaction)

Additionally, a few parameters are steered to define the beams and their kinematics:

- `pdgIds` (`vector<int>`) for the specification of positive-z and negative-z beam PDG, or HI identifiers. For historical/backward-compatibility reasons, one may also use the following parameters:
    - `beam1id` and `beam2id` for the PDG identifier of positive-z and negative-z (resp.) incoming beams
    - `beam1A/beam1Z`, and `beam2A/beam2Z` may be used for the mass/atomic numbers of HI beams
- `energies` (`vector<double>`) for the specification of positive-z and negative-z beam energies (in GeV)
- `pz` (`vector<double>`) for the specification of positive-z and negative-z longitudinal beam momenta (in GeV/c). As from version 1.4.0, these are expressed **per nucleon** for HI beams

In the case of symmetric beam particles, the `sqrtS` (`double`) parameter may also be used to directly specify the two-beam centre-of-mass energy (in GeV).
```
````

(lpair)=

## LPAIR’s $\ggll$

The $pp \rightarrow p^{(\ast)}(\ggll)p^{(\ast)}$ process was first described and implemented in the early 1990s as a Fortran code: `LPAIR` {cite}`Baranov:1991yq`.
In CepGen, it can be reached through the [`lpair`](/raw-modules.md#proclpair) process.
It allows to compute the cross-section and generate events for the $\ggll$ process for ee, ep, and pp collisions.
All charged fermions may be produced, as from version 1.2.0, and asymmetric beams (e.g. ep, or pPb) are supported since version 1.2.2.

A phenomenological review of both this process and its first implementation in `LPAIR` may be found in {cite}`Vermaseren:1982cz`.

The object is implemented as [`LPAIR`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/LPAIR.cpp), and a list of process-specific steering parameters can be found [here](/raw-modules.md#proclpair).

(factorised-processes)=

## Factorised processes

This section describes the different techniques used to simplify the computation of a central exclusive process through the factorisation of its total matrix element into sub-blocks:

- a parton-from-beam particle flux, encompassing all kinematic features of a "physical" emission, possibly leaving the beam particle on-shell (i.e. surviving the emission), or in a diffractive state (possibly dissociating into a hadronic jet) ;
- a parton-parton matrix element, e.g. a $\gamma\gamma\to X$ process, much easier to compute than the full beam-beam interaction $S$-matrix.

CepGen gives the user a relative freedom in its implementation of factorised, two-parton level processes.
As of version 1.2.0, two main parton emission types (and central matrix element definitions) are indeed handled:

- a standard, collinear parton emission, with a $x$ (inelasticity) and $Q^2$ squared momentum transfer dependence, implying a full momentum transfer along the beam direction (conventionally, the $z$-axis) ; this technique is used in many other Monte Carlo generators for the simulation of CEPs ;
- a parton $\kt$-dependent emission, also involving a dependence in the transverse parton virtuality, $\kt$, involving a broader definition of the phase space (i.e. more time-consuming, but more precise).

To be considered as a valid factorised process implementation in CepGen, the user class is required to derivate from a {cepgen}`cepgen::proc::FactorisedProcess` base class, with a few required user-overriden methods.
See [this page](processes-devel.md#c-interface) for a detailed description of these methods.

### Collinear parton emission

In this approximation, the incoming partons do not carry any primordial transverse momentum, and the beam-level cross section is obtained through the convolution of the on-shell $\gamma\gamma\to X$ matrix element with two parton fluxes:

```{math}
\mathrm d\sigma = \int \mathrm dx_1~f_{\gamma/p}(x_1) \int \mathrm dx_2~f_{\gamma/p}(x_2) ~ \mathrm d\hat\sigma_{\gamma\gamma\to X}(x_1x_2s).
```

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

The two fluxes are steered through the `partonFluxes` attribute of the incoming kinematics block.
Among [all collinear fluxes handled](/raw-modules.md#collflux), one may quote:

- `EPAFlux`, the equivalent photon approximation, for any of the [form factors modellings](/raw-modules.md#formfac) ;
- `DreesZeppenfeld`, for the elastic photon emission from a proton ;
- `KTIntegrated`, for the numerical integration over $\kt$ of any of the unintegrated fluxes described below ;
- `lhapdf`, `apfel`, and `pythia8`, through their respective add-ons ;
- `gammaUPC`, for an interface to the single-beam photon flux of [gamma-UPC](https://www.lpthe.jussieu.fr/~hshao/gammaupc.html).

  ```{versionadded} 1.4.0
  ```

### $\kt$-factorised processes

The $\kt$ factorisation, described in detail in {cite}`daSilveira:2014jla` through the $\ggff$ process listed above, allows to provide a "physical" modelling of this $\kt$ dependence, commonly introduced as a simple gaussian smearing, e.g. in Pythia 8 (see the [`BeamRemnants:primordialKT`](https://pythia.org/latest-manual/BeamRemnants.html) flag).

For instance, a $pp\to p^{(\ast)}(\ggx)p^{(\ast)}$ matrix element can be factorised through the following formalism:

```{math}
\mathrm d\sigma = \int \frac{\mathrm d^2{\mathbf q_{\mathrm T}^2}_1}{\pi {\mathbf q_{\mathrm T}^2}_1}
                    {\cal F}_{\gamma/p}^{\rm el/inel}(x_1,{\mathbf q_{\mathrm T}^2}_1)
                    \int \frac{\mathrm d^2{\mathbf q_{\mathrm T}^2}_2}{\pi {\mathbf q_{\mathrm T}^2}_2}
                    {\cal F}_{\gamma/p}^{\rm el/inel}(x_2,{\mathbf q_{\mathrm T}^2}_2) ~ \mathrm d\sigma^\ast,
```

where $\mathcal F_{\gamma/p}^{\rm el/inel}(x_i,\vecqt_i)$ are unintegrated parton densities, and $\mathrm d\sigma^\ast$ the hard process factorised out of the total matrix element.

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

[All unintegrated fluxes](/raw-modules.md#ktflux) are steered through the same `partonFluxes` attribute as in the collinear case.
Whenever unspecified, a default modelling is chosen according to the type of beam particle (proton, lepton, or heavy ion), and the kinematics regime requested.

As from version 1.4.0, the `CepGenTMDlib` add-on also provides the `tmd` flux, interfacing all transverse momentum-dependent parton densities collected in [TMDlib](https://tmdlib.hepforge.org/).
As these are already integrated over the remnants' states, the diffractive mass $M_X$ is not part of the phase space integrated by the process in that case.

### Implementations

#### $\ggff$ process

The photon transverse momentum-dependant description of this process was previously developed in `PPtoLL`, and described in {cite}`daSilveira:2014jla`.
Since it now also supports the quark-antiquark production (thus all charged fermions), it is defined as the [`pptoff`](/raw-modules.md#procpptoff) process in CepGen, implemented in the [`PhotonPhoton2FF`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2FF.cpp) object.

##### Process-specific options

- `method` (integer): switch between the three matrix element definitions:
    - `0`: on-shell amplitude,
    - `1`: off-shell amplitude (default value, only defined for $\kt$-factorised partons),
    - `2`: [helicity amplitudes](#helicity-amplitudes).
- `pair` (integer/PDG): PDG identifier of the fermion pair to be produced in the final state. It can take the following values:
    - `PDG.electron := 11`: $e^+e^-$ pair production
    - `PDG.muon := 13`: $\mu^+\mu^-$ pair production
    - `PDG.tau := 15`: $\tau^+\tau^-$ pair production
    - `PDG.down`, `PDG.up`, `PDG.strange`, `PDG.charm`, `PDG.bottom`, `PDG.top` (or equivalently `1-6`): quark pair production.

  Any other charged fermion [registered in the PDG library](/cards-python.md#pdg-block) may also be used, e.g. for the [production of a chargino pair](https://github.com/cepgen/cepgen/blob/main/Cards/pptocharginos_cfg.py).

#### $\gg{S^+S^-}$ process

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

##### Process-specific options

- `method` (integer): as for the $\ggff$ process described above ;
- `pair` (integer/PDG): PDG identifier of the scalar pair to be produced in the final state.

#### $\ggww$ process

The two-photon production of gauge boson pairs process, i.e. $pp \rightarrow p^{(\ast)}(\ggww)p^{(\ast)}$, is implemented as the [`pptoww`](/raw-modules.md#procpptoww) process, in the [`PhotonPhoton2WW`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2WW.cpp) object, featuring the on-shell and off-shell matrix elements reviewed in {cite}`Luszczak:2018ntp`.

##### Process-specific options

- `method` (integer): switch between the two matrix element definitions:
    - `0`: on-shell amplitude {cite}`Denner:1995jv`,
    - `2`: off-shell amplitude {cite}`Nachtmann:2005en,Nachtmann:2005ep`, computed from the [helicity amplitudes](#helicity-amplitudes) (default value).
- `model` ({cepgen}`cepgen::ParametersList`): helicity amplitudes modelling to be used, only for the latter method (default is `standardModel`) ;
- `polarisationStates` (int): switch between all combinations of polarisation states to be included in the matrix element. It can take the following values:
    - `0`: all contributions,
    - `1`: longitudinal-longitudinal,
    - `2`: longitudinal-transverse,
    - `3`: transverse-longitudinal,
    - `4`: transverse-transverse.

  Alternatively, a parameters block may be used to specify the list of polarisations (`-1`, `0`, and `1`) for each of the two bosons, through its `W1` and `W2` attributes.

```{important}
Prior to version 1.4.0, the off-shell amplitude was selected with `method = 1`.
This value is still properly parsed for legacy configurations, but we encourage you to update your scripts accordingly.
```

#### $\gg{ZZ}$ process

```{versionadded} 1.4.0
```

As this process is forbidden at tree level in the standard model, the [`pptozz`](/raw-modules.md#procpptozz) process, implemented in the [`PhotonPhoton2ZZ`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2ZZ.cpp) object, only accounts for the contribution of anomalous quartic gauge couplings.

##### Process-specific options

- `model` ({cepgen}`cepgen::ParametersList`): helicity amplitudes modelling to be used (default, and only model currently provided, is `dim6EFTzz`) ;
- `polarisationStates`: as for the $\ggww$ process described above.

(helicity-amplitudes)=

### Helicity amplitudes

```{versionadded} 1.4.0
```

All factorised two-photon processes listed above can compute their central matrix element from a set of helicity amplitudes, when selecting `method = 2`.
The modelling is then chosen through the `model` attribute of the `processParameters` block.
The following ones are currently handled:

- `fermionQED`, and `scalarQED` for the QED production of a pair of charged fermions, or scalars ;
- `standardModel` for the tree-level $\ggww$ production ;
- `W`, `Wbar`, `PhiW`, `PhiWbar`, `PhiB`, `PhiBbar`, `WB`, and `WbarB` for the anomalous $\ggww$ couplings described in {cite}`Nachtmann:2005en,Nachtmann:2005ep` ;
- `dim6EFTww`, and `dim6EFTzz` for the dimension-6 anomalous quartic gauge couplings.

For the latter two, the couplings $a_0^{W/Z}/\Lambda^2$ and $a_C^{W/Z}/\Lambda^2$ (in GeV¯²) are respectively steered through the `a0w`/`a0z`, and `acw`/`acz` parameters.
In the $W^+W^-$ case, the `includeSM` boolean allows to switch on or off the standard model contribution, and its interference with the anomalous one.

Additionally, a `formFactor` can be specified to tame the growth of the anomalous amplitudes with the two-photon mass $W$. Two modellings are provided:

- `dipole`, for a $a\to a/(1+W^2/\Lambda_{\rm cutoff}^2)^n$ scaling, with $\Lambda_{\rm cutoff}$ and $n$ the `scale` (in GeV) and `exponent` parameters ;
- `sharp`, for a simple cut-off at $W$ = `scale`.

For instance, to study the effect of a single $a_0^W$ coupling with a 500 GeV cut-off scale:

```python
processParameters = cepgen.Parameters(
    mode = cepgen.ProcessMode.ElasticElastic,
    method = 2,
    model = cepgen.Module('dim6EFTww',
        a0w = 1.e-6,
        formFactor = cepgen.Module('dipole', scale = 500., exponent = 2.),
        includeSM = True,
    ),
)
```

Two full steering cards are provided for the [$W^+W^-$](https://github.com/cepgen/cepgen/blob/main/Cards/pptoww_eft_cfg.py), and [$ZZ$](https://github.com/cepgen/cepgen/blob/main/Cards/pptozz_eft_cfg.py) cases.

## Validation

A collection of comparisons between the various implementations of the $\ggll$ process may be found [here](/processes-comparisons.md).

## Other processes

The following processes are developed in separate repositories, and can be loaded at runtime [as any other add-on](/usage.md):

- the [diffractive vector meson production](/processes-diffvm.md), in [CepGenDiffVM](https://github.com/cepgen/CepGenDiffVM) ;
- any process generated through the [MadGraph5_aMC@NLO interface](/processes-madgraph.md).
