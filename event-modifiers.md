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

In dissociative photon emission, the diffractive state of mass $M_X$ is approximated as a valence quark tied to a diquark system in a beam remnant.
As from version 1.4.0, the definition of this partonic content is common to all hadronisers, hence easing the comparison between fragmentation models.
It can be steered through the following parameters:

- `remnantsFragmentation`: switch on/off the fragmentation of the beam remnants,
- `primordialKt`: RMS of the transverse momentum (in GeV) of the spectator system, relative to the beam axis,
- `maxTrials`: maximal number of hadronisation attempts for each dissociated system,
- `momentumTolerance`: maximal relative difference in the momentum balance between this system and its products.

The products of this fragmentation are continuously [compared](/processes-comparisons.md#validation-hadronisers) between all these algorithms.

```{validation} comparison_hadronisers_
:collapsed:
:title: Validation: comparison of the remnants fragmentation algorithms
```

A non-exhaustive list of hadroniser interfacing modules is described below.

### `pythia6`

```{versionadded} 0.9.6
```

```{doxygenclass} cepgen::pythia6::Hadroniser
:outline:
```

This legacy fragmentation module mimics the original LPAIR Jetset interfacing.
The flavours mixing is performed randomly on an event-by-event basis (with values chosen in $(u,ud_0)$, $(u,ud_1)$, and $(d,uu_1)$).

### `pythia8`

```{versionadded} 0.9
```

```{doxygenclass} cepgen::pythia8::Hadroniser
:outline:
```

This module allows both the Lund string fragmentation of the beam remnants, and the decay of unstable particles produced in the central system.

All [Pythia 8 settings](https://pythia.org/latest-manual/) can be steered through a set of strings, fed before (`preConfiguration`), or along with the process initialisation (through all blocks listed in `processConfiguration`).
A base configuration is provided in the Python configuration files, and can be modified through cloning:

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

This module interfaces the cluster hadronisation algorithm of Herwig 6.
A base configuration can be found in `Config.Hadronisation.herwig6_cfi`.

### `sherpa`

```{versionadded} 1.4.0
```

```{doxygenclass} cepgen::sherpa::Hadroniser
:outline:
```

This module interfaces the fragmentation (`AHADIC++` cluster model by default), and hadron decays (`HADRONS++`) algorithms of Sherpa 3.
A base configuration can be found in `Config.Hadronisation.sherpa_cfi`.

In addition to the parameters common to all hadronisers, one may quote:

- `fragmentation`: fragmentation algorithm to use, either `Ahadic`, or `Pythia8` for the Lund string model (if enabled in your Sherpa installation),
- `hadronDecays`: switch on/off the decay of unstable hadrons,
- `runCard`: path to an optional Sherpa YAML run card for the tuning of these two algorithms.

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
