# Two-photon pair production processes

This page lists the two-photon (and, for quark pairs, gluon-gluon) pair production processes natively provided by CepGen.
All of them are [factorised processes](/processes-factorised.md), and can thus be run with either collinear or $\kt$-dependent incoming partons, and with any of the parton fluxes listed there.

| Process                                | Name                                        | Central system                    | Default matrix element |
| -------------------------------------- | ------------------------------------------- | --------------------------------- | ---------------------- |
| [$\ggff$](#ggff-process)               | [`pptoff`](/raw-modules.md#procpptoff)      | charged leptons, quarks, or any charged fermion | off-shell     |
| [$\gg{S^+S^-}$](#ggss-process)         | [`pptoss`](/raw-modules.md#procpptoss)      | charged scalars                   | off-shell              |
| [$\ggww$](#ggww-process)               | [`pptoww`](/raw-modules.md#procpptoww)      | $W^+W^-$                          | helicity amplitudes    |
| [$\gg{ZZ}$](#ggzz-process)             | [`pptozz`](/raw-modules.md#procpptozz)      | $ZZ$ (anomalous couplings only)   | helicity amplitudes    |

For the production of lepton pairs, the full $2\to4$ matrix element of the [LPAIR process](/processes-lpair.md) may also be used.

## Matrix element computation methods

All these processes share the same `method` (integer) parameter to select the definition of the central matrix element:

- `0`: **on-shell** amplitude, evaluated for real incoming photons from the partonic Mandelstam variables $\hat s$, $\hat t$, and $\hat u$. It can be used in both factorisation schemes, the parton transverse momenta being only accounted for in the kinematics ;
- `1`: **off-shell** amplitude, accounting for the photons virtualities and transverse momenta in the matrix element itself. It is only defined for $\kt$-factorised partons ;
- `2`: **[helicity amplitudes](#helicity-amplitudes)**, in which the squared matrix element is built from the amplitudes of all incoming photons and outgoing particles polarisation states. For $\kt$-factorised photons, these are polarised along their respective transverse momenta.

The contributions of the various photon polarisation states in the off-shell matrix element can be weighted through the `offShellParameters` block, with its `termLL` (fully longitudinal), `termLT` (cross-polarisation), `termTT` (fully transverse), and `termtt` (transverse azimuthal correlation) relative weights, along with the `mat1` and `mat2` symmetry factors of the two incoming photons.

(ggff-process)=

## $\ggff$ process

The photon transverse momentum-dependant description of this process was previously developed in `PPtoLL`, and described in {cite}`daSilveira:2014jla`.
Since it now also supports the quark-antiquark production (thus all charged fermions), it is defined as the [`pptoff`](/raw-modules.md#procpptoff) process in CepGen, implemented in the [`PhotonPhoton2FF`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2FF.cpp) object.

For quark pairs, a sum over the final state colours is applied on the photon-induced matrix element.
The gluon-induced production of a quark pair is also handled when gluon fluxes are used (e.g. the `KMR` unintegrated gluon density, through the `ProtonFlux.GluonKMR` shortcut), the $4\pi\alpha_S/2$ coupling of each gluon replacing the electromagnetic one.

### Process-specific options

- `method` (integer): one of the [matrix element computation methods](#matrix-element-computation-methods) listed above (default: `1`) ;
- `pair` (integer/PDG): PDG identifier of the fermion pair to be produced in the final state. It can take the following values:
    - `PDG.electron := 11`: $e^+e^-$ pair production
    - `PDG.muon := 13`: $\mu^+\mu^-$ pair production
    - `PDG.tau := 15`: $\tau^+\tau^-$ pair production
    - `PDG.down`, `PDG.up`, `PDG.strange`, `PDG.charm`, `PDG.bottom`, `PDG.top` (or equivalently `1-6`): quark pair production.

  Any other charged fermion [registered in the PDG library](/cards-python.md#pdg-block) may also be used, e.g. for the [production of a chargino pair](https://github.com/cepgen/cepgen/blob/main/Cards/pptocharginos_cfg.py).
- `model` ({cepgen}`cepgen::ParametersList`): helicity amplitudes modelling, only used for `method = 2` (default: `fermionQED`).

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

### Process-specific options

- `method` (integer): as for the $\ggff$ process described above ;
- `pair` (integer/PDG): PDG identifier of the scalar pair to be produced in the final state ;
- `model` ({cepgen}`cepgen::ParametersList`): helicity amplitudes modelling, only used for `method = 2` (default: `scalarQED`).

(ggww-process)=

## $\ggww$ process

The two-photon production of gauge boson pairs process, i.e. $pp \rightarrow p^{(\ast)}(\ggww)p^{(\ast)}$, is implemented as the [`pptoww`](/raw-modules.md#procpptoww) process, in the [`PhotonPhoton2WW`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2WW.cpp) object, featuring the on-shell and off-shell matrix elements reviewed in {cite}`Luszczak:2018ntp`.

### Process-specific options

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

Example steering cards are provided for the [$\kt$-factorised](https://github.com/cepgen/cepgen/blob/main/Cards/pptoww_cfg.py), and [collinear](https://github.com/cepgen/cepgen/blob/main/Cards/pptoww_coll_cfg.py) cases.

(ggzz-process)=

## $\gg{ZZ}$ process

```{versionadded} 1.4.0
```

As this process is forbidden at tree level in the standard model, the [`pptozz`](/raw-modules.md#procpptozz) process, implemented in the [`PhotonPhoton2ZZ`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/PhotonPhoton2ZZ.cpp) object, only accounts for the contribution of anomalous quartic gauge couplings.
Its matrix element is always computed from the helicity amplitudes.

### Process-specific options

- `model` ({cepgen}`cepgen::ParametersList`): helicity amplitudes modelling to be used (default, and only model currently provided, is `dim6EFTzz`) ;
- `polarisationStates`: as for the $\ggww$ process described above.

(helicity-amplitudes)=

## Helicity amplitudes

```{versionadded} 1.4.0
```

All two-photon processes listed above can compute their central matrix element from a set of helicity amplitudes, when selecting `method = 2`.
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

The helicity amplitudes method is also the only one supporting central systems made of two particles of different masses.
