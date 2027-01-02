# Python configurations

The default steering format for CepGen is Python 3 configuration files.

Thanks to the huge modularity Python allows (e.g. through `import` statements, dynamic typing, and large choice of widely-used modules), the configuration overhead is largely reduced, allowing the user to concentrate on the physics process definition.

The steering capability, and deployment of all overhead scripts relies on the `CepGenPython` add-ons library.
This latter obviously relies on the Python C API presence (`python3-devel` or `python3-dev` packages on RPM/DEB managers respectively) on the machine at compile or installation time.

Two core object types (both inheriting from Python’s `dict` containers) are imported in the scripting scope through the general statement:

```python
import Config.Core as cepgen
```

When parsed by one of the CepGen executables, all paths required for this import are automatically set.
To use it from a standalone Python shell, you may have to override the Python search path to let it know about the CepGen path too:

```bash
export PYTHONPATH=/path/to/install/share/CepGen/python:/path/to/install/share/CepGen/python_modules:$PYTHONPATH
```

In case of failure, it might be useful to ensure the `CEPGEN_PATH` environment variable is well set to your CepGen sources path.
This latter is not required if you installed CepGen through pre-compiled packages.

Beside the `Config` directory, hosting the base definitions, a Python counterpart of all modules found at compilation time is automatically generated with their default parameters values.
These are sorted by category (`Processes`, `Integrators`, `EventModifiers`, `OutputModules`, `StructureFunctions`, `FormFactors`, ...), and can be imported in your steering card, e.g. for the `Vegas` integrator:

```python
from Integrators.vegas_cfi import vegas
```

Once all set, you will have access to the two types described above: `Module`, and `Parameters`.
The earlier is a subset of the latter, with the first string-type attribute defining the module name.

The common usage for such a module definition is, for instance:

```python
import Config.Core as cepgen
module = cepgen.Module('my_first_module', foo = 'bar')
```

Additionally, as of CepGen version 0.9.7, a third base type, i.e. a sequence of modules (inherited from Python's `list` containers) is introduced.
It allows to define an ordered chain of modules to launch, for instance to modify the events content according to an external library or trigger a chain of output modules at each event generation.

In [this page](/python-containers.md), one can see an illustrated example of this `Module`/`Parameters`/`dict` and `Sequence`/`list` relations.

Several blocks are required to be defined in a CepGen steering card.
In the following sections, you may find a non-exhaustive (and evolving) list of such attributes.

## `integrator` module block

This collection of parameters allows the user to steer the cross section estimation part of the run.

As of version 0.8 of CepGen, the three GSL implementations of the following integration algorithms are supported:

- `Vegas` by Lepage {cite}`Lepage:1977sw`,
- `MISER` stratified sampling by Press et al. {cite}`Press:1989vk`,
- `plain` "hit-and-miss" algorithm.

Since then, several add-ons were introduced, to quote a few:

- a "`Naive`" Boost integrator, as documented in [the official Boost documentation](https://www.boost.org/doc/libs/1_81_0/libs/math/doc/html/math_toolkit/naive_monte_carlo.html),
- an interface to `ROOT`'s [ROOT::Math::IntegratorOneDim](https://root.cern.ch/doc/master/classROOT_1_1Math_1_1IntegratorOneDim.html) and [ROOT::Math::IntegratorMultiDim](https://root.cern.ch/doc/master/classROOT_1_1Math_1_1IntegratorMultiDim.html) general purpose MC integrator algorithms, and the more specific interface to the [TFoam](https://root.cern.ch/doc/master/classTFoam.html) implementation of the FOAM algorithm {cite:p}`Jadach:2002kn`,
- the various interfaces to the integrators of the `Cuba` suite: `cuba_vegas`, `cuba_suave`, `cuba_divonne`, and `cuba_cuhre`, as documented in [the official Cuba library documentation from FeynArts](https://feynarts.de/cuba/).

The default parameters for each of these can be found [here](/raw-modules.md#integr).

### Usage

To import one of these modules in your steering card, we advise you to load it into a private variable, and modify its attribute through cloning (to avoid strange behaviours in complex chains with Python's reference modification).
For instance, to import (and steer) the Vegas algorithm:

```python
from Integrators.vegas_cfi import vegas as _integ
# ...
integrator = _integ.clone(
    iterations = 5,
    verbosity = 0,
    # ...
)
```

But you can also define the module directly (instead of the Python-steered configuration loaded through the `import` method above, the [default module parameters](/raw-modules.md#integr) will be loaded instead).

## `generator` module block

This {cepgen}`collection of parameters <python::Config::generator_cfi::generator>` allows the user to steer the event generation part of the run.

### Variable definition

```{doxygenvariable} python::Config::generator_cfi::generator
```

### Members

- `numEvents`: number of events to generate in this run
- `numPoints`: number of points to generate in integration time
- `printEvery`: period at which the event content will be dump in the terminal when generating events
- `numThreads`: number of threads to use to generate events (see [here](/usage.md#events-generation) for more details)
- `worker`: events generation algorithm, to be chosen from [this list](/raw-modules.md#evtgen)

## `eventSequence` sequence block

As of version 0.9.7 of CepGen, an ordered collection of modification algorithms can be triggered on an event-by-event basis
for the modification, hadronisation, correction, ... of the full event kinematics.

The full list and description of algorithms with an interfacing already implemented in CepGen [may be found here](/event-modifiers.md).

Being sequential, this block acts on a _first-come, first-served_ basis, hence if two hadronisers/decay modules are to be triggered
one after the other, the first defined in this sequence will act the first.

````{important}
Prior to version 0.9.7, this sequence was defined as a single `hadroniser` module.
This latter is still properly parsed for legacy configurations, but we encourage you to update your scripts
accordingly.

For instance:

```python
hadroniser = cepgen.Module('pythia8')
```

should become

```python
pythia = cepgen.Module('pythia8')
eventSequence = cepgen.Sequence(
    pythia,
)
```
````

(pdg-block)=

## `PDG` parameters block

The {mod}`PDG` module consists of a `PDG` container object holding the list of particles definitions is parsed by the CepGen core at the initialisation level, and utility functions.

The former allows to specify new PDG members and propagate their properties for its usage in all parts of the framework.

A single `registerParticle` utility function allows to add such a particle in one single line before the `process` block definition.
Its arguments are the PDG identifier and name of this particle, and (optionally) its mass and width (in GeV), charge (in units of $e$), colour factor, and spin. For instance:

```python
from Config.PDG_cfi import PDG, registerParticle
registerParticle(1000024, 'chargino_1', mass=150., charge=1., colour=0, spin=0.5)
```

can then be accessed through `PDG.chargino_1`.

```{note}
As from version 1.4.0, the particle's spin is used instead of a fermion/boson flag.
The properties (e.g. the mass) of any particle already defined in the PDG library can also be overridden this way.
```

````{toggle}
```{doxygennamespace} python::Config::PDG_cfi
:members:
```
````

## `process` module block

This block comes as a required `Module` object defined in the general scope.
Its first feature is to specify the process to account for in the user-defined run.
See the list of processes section of the left hand side menu to find your model of interest.

### `process.inKinematics` parameters block

A `pz` Python pair (or list) of floating point numbers allows to specify the two incoming beam particles’ longitudinal momentum (in GeV, and per nucleon for heavy ions).
The `sqrtS` (or, equivalently, `cmEnergy`) keyword can also be used to define directly the centre of mass energy $\sqrt{s}$ of the two incoming beams for symmetric, head-on collisions.
In that latter case, $p _ {z,1-2} = \pm \sqrt{s}/2$.

Equivalently, a `pdgIds` pair/list of [integer-type PDG identifiers](http://pdg.lbl.gov/2007/reviews/montecarlorpp.pdf) (complete list handled {ref}`here <pdg-block>`) may be used to control beam particles type.
For instance, a proton-proton initial state is defined as `pdgIds = (2212, 2212)`, or equivalently `(PDG.proton, PDG.proton)`.
We advise you to always specify this attribute, as the mass and form factors of the beam particles depend on it.

The `structureFunctions` attribute specifies the $F _ {2/L}(\xbj,Q^2)$ structure function to use in the parameterisation of the incoming photon fluxes.
The name of the structure functions set (see [the complete list here](/structure-functions.md)), starting with a lower case letter, has to be prepended by `StructureFunctions`.

For instance, the *Suri-Yennie* set may either be selected through the `cepgen.StructureFunctions.suriYennie` object, or its name, `cepgen.Module('SuriYennie')`.

```{important}
In older versions of CepGen, this set was a collection of enumerated values, starting with an upper case letter (e.g. `StructureFunctions.SuriYennie`).
Please update your scripts accordingly.
```

Similarly, the `formFactors` attribute specifies the pair of [elastic form factors](/raw-modules.md#formfac) to use for the two beams, and `partonFluxes` the pair of [parton fluxes](/processes-factorised.md#parton-fluxes) for all factorised processes.
For heavy ion beams, these form factors [have to be specified](/processes-factorised.md#heavy-ions-form-factors), as the proton ones are used by default.
The `Config.ktFluxes_cff` and `Config.collinearFluxes_cff` fragments are collecting the most common definitions of the latter.

### `process.outKinematics` parameters block

The kinematics phase space to be used in the integration and events production can be specified using a set of cuts applied on the matrix element level:

- `pt`: single central particle transverse momentum range definition,

- `energy`: single central particle energy range definition,

- `eta`: single central particle pseudo-rapidity range definition,

- `rapidity`: single central particle rapidity range definition,

- `mx`: outgoing excited proton mass range definition,

- `xi`: fractional longitudinal momentum loss $\xi = \Delta p/p$ of the two outgoing beam particles (or dissociated systems), as described [below](#xi-cuts).

  ```{versionadded} 0.9.2
  ```

Additionally, the central system as a whole can be constrained with the `invmass` (invariant mass), `ptsum` (transverse momentum), `ptdiff`, `dphi`, and `rapiditydiff` (differences in transverse momentum, azimuthal angle, and rapidity between its two particles) ranges.

Cuts can also be applied to a given type of particle only, through the `cuts` dictionary, indexed by PDG identifier.
For instance, to select the leptons produced in the decay of a pair of $W$ bosons:

```python
outKinematics = cepgen.Parameters(
    pt = (0.,),  # for each W boson
    cuts = {
        11: cepgen.Parameters(pt = (20.,), eta = (-2.5, 2.5)),  # electrons
        13: cepgen.Parameters(pt = (20.,), eta = (-2.5, 2.5)),  # muons
    },
)
```

```{versionchanged} 1.4.0
The general cuts listed above are applied to the central particles as produced by the process, i.e. **before** any [event modification algorithm](/event-modifiers.md) (particles decay, final state radiation, mass smearing, ...).
Only the particle-specific `cuts` are applied **after** these algorithms, and therefore also account for the decay products.
```

```{versionchanged} 1.5.0
If a process already handles the decay of a resonance, the latter is not accounted for in these cuts anymore: only its decay products are.
Previously, the resonance was counted along with its decay products, e.g. in the invariant mass of the central system.
```

(xi-cuts)=

#### Fractional momentum loss of the beam particles

The `xi` range is useful for instance to reproduce the acceptance of forward proton spectrometers.
It can be specified either as a single range, applied to both beams, or as one range for the positive-z, followed by one for the negative-z beam:

```python
xi = (0.02, 0.15)                 # same range for both beams
xi = ((0.02, 0.15), (0.03, 0.2))  # positive-z, then negative-z beam
xi = ((0.02, 0.15), (0., 1.))     # selection on the positive-z beam only
```

```{versionchanged} 1.5.0
Separate ranges can be specified for the two beams.
This selection is also applied to the beam particles scattered elastically, for which it was previously ignored: the cross sections obtained with this cut are therefore lower than in the earlier versions for elastic, and single-dissociative processes.
For a dissociated beam, it is evaluated for the whole outgoing system, instead of each of its fragments.
```

(process-parameters)=

### `process.processParameters` parameters block

This block is a generic placeholder for all process-dependent parameters.
The usual basic parameter for this block is the process mode, which tells about the type of kinematics to be considered when defining its phase space:

```{doxygenclass} python::Config::ProcessMode_cff::ProcessMode
:members:
:undoc-members:
```

A [gap survival factor](/survival-factors.md) can also be specified in this block for all processes, through its `survivalFactor` attribute.

See the description page of each process to get a list of supported parameters to include in this collection.

## `output` module/sequence block

Like the `eventSequence` block described above, the steering of output module(s) is operated through the definition of an `output` sequence of modules.
Even for one single module, this latter has to be enclosed in a `cepgen.Sequence` object.

(configuration-card-example-python)=

## Configuration card example

The generation of 100k single-dissociative $\gg{\mu^+\mu^-}$ events at 13 TeV with the [LPAIR matrix element](/processes-lpair.md) implementation with the following phase space cuts:

- $\pt(\mu^\pm)>$ 25 GeV, $\lvert\eta(\mu^\pm)\rvert< $ 2.5
- 1.07 \$\< M_X \<\$ 1000 GeV

can be steered using the following card:

```python
import Config.Core as cepgen
from Config.generator_cfi import generator as gentmpl
from Config.PDG_cfi import PDG

process = cepgen.Module('lpair',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.InelasticElastic, # single-dissociation
        pair = PDG.muon, # or, equivalently, 13
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        pz = (6500., 6500.), # or sqrtS = 13.e3,
        structureFunctions = cepgen.StructureFunctions.suriYennie,
    ),
    outKinematics = cepgen.Parameters(
        pt = (25., ),
        energy = (0., ),
        eta = (-2.5, 2.5),
        mx = (1.07, 1000.),
    )
)

generator = gentmpl.clone(
    numEvents = 100000,
)

output = cepgen.Sequence(
    cepgen.Module('lhef', filename = 'lpair-example.lhef'),
)
```

This configuration is equivalent to the *LPAIR card* shown [here](/cards-lpair.md#configuration-card-example-lpair).
