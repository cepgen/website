# Event modification algorithms

The user's needs may sometimes require the modification on an event-by-event basis of the process-generated particles kinematics and relationships,
for instance in the scope of a beam particles remnants (dissociative proton states, for instance) hadronisation/fragmentation or unstable particles decays.

Several interfaces to external algorithms are therefore provided as CepGen add-ons, and easily steerable through the `eventSequence` sequential block (in [Python](/cards-python.md) cards) or `HADR` variable (in [LPAIR-like](/cards-lpair.md) cards).
All modules are derived from a common {cepgen}`cepgen::hadr::Hadroniser` class itself derived from a {cepgen}`cepgen::EventModifier` object, both described below:

```{doxygenclass} cepgen::EventModifier
:outline:
```

Detailed description

````{toggle}
```{doxygenclass} cepgen::EventModifier
:members:
:no-link:
```
````

As for all named modules, an automatically generated list of the algorithms interfaces and their steering parameters can be found [here](/raw-modules.md#evtmod).

(hadronisers)=

## Hadronisers

Hadronisers are a sub-class of modifiers that are affecting the outgoing particles kinematics, and possibly induce a reweighting of each event.
They all derivate from a base object:

```{doxygenclass} cepgen::hadr::Hadroniser
:outline:
```

Detailed description

````{toggle}
```{doxygenclass} cepgen::hadr::Hadroniser
:members:
:no-link:
```
````

### Common treatment of the dissociated systems

In dissociative photon emissions, the process only provides the four-momentum of each diffractive state of mass $M_X$, produced in place of the dissociated beam particle.
As from version 1.4.0, the partonic content of this system, and the way it is handed to the fragmentation algorithm, are common to all hadronisers, hence easing the comparison between fragmentation models.
For each event, and for each dissociated beam only (the elastic ones are left untouched):

1. the diffractive state is approximated as a colour-singlet system made of a struck valence (anti)quark and a spectator (anti)diquark.
   Their flavours are drawn randomly, according to relative weights set by each algorithm (see the table below), and their masses are taken from the algorithm's own particles table ;
2. in the rest frame of the diffractive system, the two partons are produced back-to-back, the spectator following the direction of the incoming beam particle.
   This direction can be smeared by a primordial transverse momentum of the spectator, drawn from a Gaussian distribution of RMS `primordialKt` ;
3. the system is fragmented at rest, and its products boosted back to the laboratory frame.
   A fragmentation is only accepted if the four-momenta of its final state particles add up to the system's one, within a relative tolerance `momentumTolerance` (relative to $M_X$).
   Otherwise, it is attempted again, up to `maxTrials` times, after which the event is rejected ;
4. the event content is only updated once all dissociated systems were successfully fragmented.
   The total number of attempts is stored in the event metadata, as `<algorithm>:num_hadronisation_trials`.

These steps are common to all hadronisers, and steered through the following parameters:

- `remnantsFragmentation` (bool): switch on/off the fragmentation of the beam remnants (default: on) ;
- `primordialKt` (float): RMS of the transverse momentum (in GeV) of the spectator system, relative to the beam axis (default: 0) ;
- `maxTrials` (int): maximal number of hadronisation attempts for each dissociated system (default: 10) ;
- `momentumTolerance` (float): maximal relative difference in the momentum balance between this system and its products (default: $10^{-6}$) ;
- `randomGenerator` ({cepgen}`cepgen::ParametersList`): [random number generator](/random-generators.md) used for the flavour content and the primordial transverse momentum of the systems ;
- `seed` (int): random seed of the fragmentation algorithm itself (default: -1, i.e. the algorithm's own default seed).

Only proton (or antiproton) dissociations are currently handled.
During the cross section integration, the hadronisers are run in a faster mode, where the remnants are not fragmented: only the central system decays (and their branching fractions), and the diffractive mass thresholds listed below are accounted for.

The following table summarises the main features of the currently supported algorithms:

| Module     | Fragmentation model                     | Valence content weights{sup}`1` | Central system decays | Diffractive mass threshold{sup}`2` | Multi-threading |
| ---------- | --------------------------------------- | ------------------------------- | --------------------- | ---------------------------------- | --------------- |
| `pythia6`  | Lund string (Jetset)                    | 1 : 4 : 4                       | yes                   | –                                  | no              |
| `pythia8`  | Lund string                             | 1 : 4 : 4                       | yes, with branching fractions reweighting | –              | yes             |
| `herwig6`  | cluster                                 | 1 : 8                           | no                    | $m_p+m_{\pi^0}$                    | no              |
| `sherpa`   | cluster (`AHADIC++`), or Lund string    | 1 : 8                           | no                    | $m_p+m_{\pi^0}$                    | no              |

{sup}`1` relative weights of the $d+(uu)_1$, $u+(ud)_0$, and $u+(ud)_1$ contents of a proton remnant, the cluster models having no $(ud)_1$ diquark. These are mirrored to antiparticles for an antiproton.

{sup}`2` lower bound on the diffractive mass for the system to be fragmented. As this threshold is also applied during the integration, the phase space points below it do not contribute to the cross section.

The algorithms not handling the decay of the central system can be chained with another one taking care of it, as a system already fragmented by a previous module is never treated twice, e.g.:

```python
from Config.Hadronisation.herwig6_cfi import herwig6
from Config.Hadronisation.pythia8_cfi import pythia8

eventSequence = cepgen.Sequence(
    herwig6,  # cluster fragmentation of the beam remnants
    pythia8.clone(remnantsFragmentation = False),  # decay of the central system only
)
```

The products of this fragmentation are continuously [compared](/processes-comparisons.md#validation-hadronisers) between all these algorithms.

```{validation} comparison_hadronisers_
:collapsed:
:title: Validation: comparison of the remnants fragmentation algorithms
```

### `pythia6`

```{versionadded} 0.9.6
```

```{doxygenclass} cepgen::pythia6::Hadroniser
:outline:
```

This legacy module mimics the original LPAIR interfacing to Jetset, the Lund string fragmentation of Pythia 6.
Each diffractive system is fragmented as a single quark-diquark string, joined (`PYJOIN`) and fragmented (`PYEXEC`) at rest.
The unstable particles of the central system are also decayed by Pythia 6, without any reweighting of the event by the branching fractions of the open decay channels.

All [Pythia 6 parameters](https://pythia.org/download/pythia6/pythia6428.pdf) (`MSTJ`, `PARJ`, `MSTU`, ...) can be steered through a set of `'NAME(i)=value'` strings, passed to the `PYGIVE` routine.
A base configuration, with a few tunes (without underlying event, CUEP6S1, or Z2*), is provided in `Config.Hadronisation.pythia6_cfi`.

```{note}
As the Fortran core of Pythia 6 relies on a global state, the events generation is performed on a single thread whenever this module is used.
```

### `pythia8`

```{versionadded} 0.9
```

```{doxygenclass} cepgen::pythia8::Hadroniser
:outline:
```

This module allows both the Lund string fragmentation of the beam remnants, and the decay of unstable particles produced in the central system.
Pythia 8 is run in its hadron-level standalone mode (no beams, nor hard process): each diffractive system is fed as a quark-diquark string, and fragmented at rest along with the subsequent decays of the hadrons produced.

For the central system, the event weight is multiplied by the branching fraction of the decay channels left open for each decayed particle.
For instance, restricting the $W$ boson decays to the leptonic channels (e.g. `'24:onMode = off'`, then `'24:onIfAny = 11 13 15'`) rescales the generated cross section accordingly.

All [Pythia 8 settings](https://pythia.org/latest-manual/) can be steered through a set of strings, fed before (`preConfiguration`), or along with the process initialisation (through all blocks listed in `processConfiguration`).
A snapshot of the full configuration used is written at the end of the run in the file given by `outputConfig` (default: `last_pythia_config.cmd`).
A base configuration, using the CUEP8M1 tune, is provided in the Python configuration files, and can be modified through cloning:

```python
import Config.Core as cepgen
from Config.Hadronisation.pythia8_cfi import pythia8

eventSequence = cepgen.Sequence(
    pythia8.clone(seed = 42),
)
```

### `herwig6`

```{versionadded} 1.4.0
```

```{doxygenclass} cepgen::herwig6::Hadroniser
:outline:
```

This module interfaces the cluster hadronisation algorithm of Herwig 6 for the dissociated beam systems.
Each system is fed to Herwig as a post-shower colour singlet, split into colourless clusters which subsequently decay into hadrons.
The central system is left untouched.

Only the cluster model parameters can be steered, through `'NAME=value'` strings: the maximal cluster mass `CLMAX`, and its power dependence `CLPOW`, the cluster mass smearing `CLSMR(1,2)`, the steepness of the mass spectrum `PSPLT(1,2)`, the spectator partons grouping `BTCLM`, the $b$-meson recombination `B1LIM`, the direction memory of clusters `CLDIR(1,2)`, and the treatment of the soft remnant clusters `IOPREM`.
A base configuration can be found in `Config.Hadronisation.herwig6_cfi`.

```{note}
As Herwig 6 relies on Fortran common blocks, its configuration is set once, when the first event is hadronised, and shared by all instances of this module in the same process: two instances with different settings cannot be run together.
The events generation is also performed on a single thread whenever this module is used.
```

### `sherpa`

```{versionadded} 1.4.0
```

```{doxygenclass} cepgen::sherpa::Hadroniser
:outline:
```

This module interfaces the fragmentation (`AHADIC++` cluster model by default), and hadron decays (`HADRONS++`) algorithms of Sherpa 3 for the dissociated beam systems.
Sherpa is run without any hard process, nor multiple parton interactions: each system is fed as a colour singlet, flagged as a beam remnant for the fragmentation algorithm.
The central system is left untouched.
A base configuration can be found in `Config.Hadronisation.sherpa_cfi`.

In addition to the parameters common to all hadronisers, one may quote:

- `fragmentation`: fragmentation algorithm to use, either `Ahadic`, or `Pythia8` for the Lund string model (if enabled in your Sherpa installation),
- `hadronDecays`: switch on/off the decay of unstable hadrons,
- `runCard`: path to an optional Sherpa YAML run card for the tuning of these two algorithms,
- `verbosity`: Sherpa output level (0 for errors only, up to 2 for informations).

Any other Sherpa setting can be given in its command-line syntax through the configuration blocks (e.g. `'AHADIC: {M_UP_DOWN: 0.3}'`), except for the few ones controlled by CepGen (event type, number of events, fragmentation and decays models, or random seed).

```{note}
As the Sherpa algorithms rely on a global state, its configuration is set once, when the first event is hadronised, and the events generation is performed on a single thread whenever this module is used.
```

## Event modifiers

### `resonanceMassSmearing`

```{versionadded} 1.4.0
```

```{doxygenclass} ResonanceMassSmearing
:outline:
```

As the central system of two-photon processes is produced on its mass shell, this module allows to smear *a posteriori* the mass of a pair of resonances (by default, $W$ bosons) according to a Breit-Wigner distribution.
The two-photon system kinematics is kept untouched.

It can be steered through the list of particles to consider, `pdgIds`, and the truncation of the mass range in units of the resonance width, `numWidths`.

```{important}
This module has to be placed before any other one handling the decay of these resonances in the `eventSequence` block, for instance:

`eventSequence = cepgen.Sequence(cepgen.Module('resonanceMassSmearing'), pythia8)`
```

### `photos`

```{versionadded} 1.0
```

```{doxygenclass} cepgen::photos::PhotosFilter
:outline:
```

### `tauola`

```{versionadded} 1.0
```

```{doxygenclass} cepgen::tauola::TauolaFilter
:outline:
```
