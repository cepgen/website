(processes-devel)=

# Development of new processes

Two possible tracks are given to the CepGen process developer: the implementation of the full matrix element, starting from the beams kinematics definition down to the event weight and event content, giving a full flexibility to the whole process definition, or using a parton-from-beam-factorised simplified implementation.

The earlier relies on a sub-classing of the {cepgen}`cepgen::proc::Process` object, already providing some useful kinematics variables of interest:

````{toggle}
```{doxygenclass} cepgen::proc::Process
:members:
:protected-members:
```
````

As noted above, to avoid code redundancy, the following helper accessors can be used to retrieve and set the various event content kinematics at the level of the process:

- {cepgen}`cepgen::proc::Process::pA`, and {cepgen}`cepgen::proc::Process::pX`, for the positive-\$z\$ incoming/outgoing beam particle's kinematics ;
- {cepgen}`cepgen::proc::Process::pB`, and {cepgen}`cepgen::proc::Process::pY`, for the negative-\$z\$ incoming/outgoing beam particle's kinematics ;
- {cepgen}`cepgen::proc::Process::q1`, and {cepgen}`cepgen::proc::Process::q2`, for the positive, and negative-\$z\$ incoming parton kinematics ;
- {cepgen}`cepgen::proc::Process::pc`, with an index (starting at 0) accessor for the central system particles' 4-momentum.

However, in most cases, such an access to the full beam dynamics and kinematics content is not necessarily required.
Therefore, the so-called factorised processes definition can be useful for most of user cases.

## Factorised processes
```{versionadded} 0.9
```

We recommend the implementation of all new processes in C++, as described below.
For prototyping, or for a quick test of a new matrix element, factorised processes can also be [written in Python](#python-interface), without any compilation step.
Finally, we conveniently provide an interface to Fortran implementations for historical reasons.
A general description of this latter can be seen down this page.

For both compiled languages, a template repository is provided to ease your first steps: [CepGenProcessExample](https://github.com/cepgen/CepGenProcessExample) for C++, and [CepGenFortranProcessExample](https://github.com/cepgen/CepGenFortranProcessExample) for Fortran.
These allow to build your process as a shared library, to be loaded into the runtime environment [with the `-a` flag](/usage.md) of the main executable, without any modification of the CepGen sources.

(c-interface)=

### C++ interface

The {cepgen}`cepgen::proc::FactorisedProcess` helper derivated-class of the earlier is introduced to allow the parton emission part to be transparent to the process developper.

```{doxygenclass} cepgen::proc::FactorisedProcess
:outline:
```

````{toggle}
```{doxygenclass} cepgen::proc::FactorisedProcess
:members:
:protected-members:
```
````

As this object is pure virtual, the two following members have to be defined for any factorised process:

- {cepgen}`cepgen::proc::FactorisedProcess::prepareFactorisedPhaseSpace`, to initialise all the process-local kinematic variables (if needed) ;
- {cepgen}`cepgen::proc::FactorisedProcess::computeFactorisedMatrixElement` to retrieve the central matrix element weight that will be convoluted to the incoming parton fluxes and the event Jacobian to form the total matrix element weight.

The two-parton (or more generally the full central kinematics) can be generated automatically by CepGen according to the two scenarios enumerated above: collinear, or transverse momentum-dependent parton emission.

As from version 1.4.0, this phase space generation is split into two independent parts.

The first one, the {cepgen}`cepgen::PartonSampler`, handles the parton flux of one single beam, along with the integration variables it requires.
One such object is built for each of the two beams, according to the `partonsGenerator` parameter (`kt`, or `coll`) of the process:

````{toggle}
```{doxygenclass} cepgen::PartonSampler
:members:
:protected-members:
```
````

The second one, the {cepgen}`cepgen::CentralPhaseSpace`, builds the momenta of all central particles from the two-parton system:

````{toggle}
```{doxygenclass} cepgen::CentralPhaseSpace
:members:
:protected-members:
```
````

Two [implementations of this mapping](/raw-modules.md#centralps) are currently provided, and automatically selected from the number of central particles declared by the process:

- `2to2`, for the production of a pair of particles (such as `pptoff` and `pptoww`), possibly of different masses ;
- `2to1`, for the production of one single resonance (such as `pptos`). By default, this latter is produced on its mass shell, but a `resonanceModel` (either `breitWigner`, `gaussian`, `crystalBall`, or `doubleCrystalBall`) can be specified to sample its mass from a given lineshape.

These mappers can be steered through the `centralPhaseSpace` parameters block of the process, for instance:

```python
centralPhaseSpace = cepgen.Parameters(
    resonanceModel = cepgen.Module('breitWigner'),
    numWidths = 25.,  # mass range to be sampled, in number of widths
)
```

Any other mapping can be provided by the process developer through the overriding of the {cepgen}`cepgen::proc::FactorisedProcess::buildCentralPhaseSpace` method.

Again, the same accessors as for {cepgen}`cepgen::proc::Process` can be used for the retrieval of the event kinematics used in computing the event weight.

Once defined, your process is added to the runtime environment using the following macro, with its name (as used in the steering cards) and class as arguments:

```cpp
REGISTER_PROCESS("my_process", MyProcess);
```

```{note}
As from version 1.4.0, events can be generated [on multiple threads](/usage.md#events-generation).
If your process relies on an object which cannot be shared between threads (e.g. Fortran common blocks, or global variables), its `singleThreaded` method should be overridden to return `true`.
```

(python-interface)=

### Python interface

```{versionadded} 1.4.0
```

Factorised processes can also be defined in Python, through the `pycepgen.FactorisedProcess` base class of the [`pycepgen` module](/usage.md#pycepgen).
Only the central matrix element is written in Python: the parton fluxes, the phase space construction, the integration, and the event generation are all handled by CepGen, exactly as for a C++ factorised process.

A Python process is a class deriving from `pycepgen.FactorisedProcess`, which:

- passes its steering parameters (a dictionary), and the list of PDG identifiers of its central system, to the base class constructor ;
- implements the `computeFactorisedMatrixElement(self) -> float` method, returning the central matrix element for the current phase space point ;
- may optionally implement the `prepareFactorisedPhaseSpace(self)` method, called once the process kinematics is set, before the integration.

For instance, the on-shell $\ggll$ matrix element of the `pptoff` process can be written as (see the full [`PhotonPhotonToLeptons`](https://github.com/cepgen/cepgen/blob/main/python/Processes/PhotonPhotonToLeptons.py) example, installed along with the CepGen Python configuration fragments):

```python
import math
import pycepgen


class PhotonPhotonToLeptons(pycepgen.FactorisedProcess):
    def __init__(self, params):
        pair = params.get('pair', 13)  # either a PDG id, or a set of particle properties
        pdgid = abs(int(pair['pdgid'] if isinstance(pair, dict) else pair))
        super().__init__(params, [pdgid, -pdgid])  # central system content
        self._m2 = pycepgen.PDG.mass(pdgid)**2
        self._q2 = pycepgen.PDG.charge(pdgid)**2

    def computeFactorisedMatrixElement(self) -> float:
        s_hat, t_hat, u_hat = self.shat(), self.that(), self.uhat()
        g2 = 4. * math.pi * self._q2 * self.alphaEM(math.sqrt(abs(t_hat)))
        ...  # squared amplitude, as a function of the partonic Mandelstam variables
```

The following accessors to the current phase space point are available from the process object:

| Accessor                                     | Quantity                                                                  |
| -------------------------------------------- | ------------------------------------------------------------------------- |
| `sqrtS()`, `s()`                             | two-beam centre of mass energy, and its square                            |
| `shat()`, `that()`, `uhat()`                 | partonic Mandelstam variables                                             |
| `wCM()`                                      | two-parton centre of mass energy                                          |
| `x1()`, `x2()`                               | longitudinal momentum fractions of the two incoming partons               |
| `t1()`, `t2()`                               | virtualities of the two incoming partons                                  |
| `q1()`, `q2()`                               | four-momenta of the two incoming partons                                  |
| `pA()`, `pB()`, and `pX()`, `pY()`           | four-momenta of the incoming, and outgoing beam particles (or remnants)   |
| `mA()`, `mB()`, and `mX()`, `mY()`           | masses of the incoming, and outgoing beam particles (or remnants)         |
| `pc(i)`                                      | four-momentum of the `i`-th central particle (starting at 0)              |
| `alphaEM(q)`, `alphaS(q)`                    | electromagnetic, and strong running couplings at the scale `q`            |

All energies are expressed in GeV, and all four-momenta are `pycepgen.Momentum` objects.
These accessors are only valid during the integration and the event generation, i.e. in the two methods listed above: a `ValueError` is raised otherwise.
The steering parameters are also reachable from the `parameters` attribute of the process object.
Note that particles given as `PDG` objects in a steering card (e.g. `pair = PDG.muon`) are passed to the process as a dictionary of particle properties, with their PDG identifier as the `pdgid` key.

The process is steered as the `python` process, with its class given through the `processClass` parameter.
In a Python steering card, the class object itself can be passed, along with the usual process, kinematics, and flux parameters:

```python
import Config.Core as cepgen
import Config.collinearProcess_cfi as coll
from Config.PDG_cfi import PDG
from Processes.PhotonPhotonToLeptons import PhotonPhotonToLeptons

process = coll.process.clone('python',
    processClass = PhotonPhotonToLeptons,
    processParameters = cepgen.Parameters(
        pair = PDG.muon,
    ),
    inKinematics = cepgen.Parameters(
        pdgIds = (PDG.proton, PDG.proton),
        sqrtS = 14.e3,
        partonFluxes = (coll.ProtonFlux.PhotonElastic, coll.ProtonFlux.PhotonElastic),
    ),
    outKinematics = coll.process.outKinematics.clone(
        pt = (25.,),
        eta = (-2.5, 2.5),
    ),
)
```

Outside of a Python steering card (e.g. from the command line, or from C++), the class is given by its importable reference, as a `'module:ClassName'` string (e.g. `processClass:'Processes.PhotonPhotonToLeptons:PhotonPhotonToLeptons'`).
An additional location can be prepended to the Python modules search path through the `path` parameter of the process.
In both cases, the class has to be defined at the level of a module (and not inside a function), so that it can be retrieved from its reference.

A full steering card is [also provided](https://github.com/cepgen/cepgen/blob/main/Cards/pptoll_python_cfg.py).

```{note}
As all Python calls are serialised by the interpreter, Python processes are always integrated and generated on a single thread.
Each phase space point also involves a call to the Python interpreter, making these processes slower than their C++ counterparts: we recommend porting your matrix element to C++ once validated, e.g. for large-scale productions.
```

The example process above is checked to reproduce, point by point, the on-shell matrix element of the C++ `pptoff` process, and is part of the [continuous validation](/processes-comparisons.md) of the $\ggll$ processes.

(fortran-interface)=

### Fortran interface

For development or testing purposes (and increased flexibility in general), Fortran definitions of physics processes can be fed and used by CepGen for cross section computation and event generation.
In this page a summary and hands-on example of such a Fortran implementation and linkage is described.

Before other things, you will have to provide the definition of your process and its topology for CepGen to handle it properly.
This requires you to fill in a set of predefined common blocks shared between your process definition and the core CepGen instance.

All these new processes are then linked to CepGen through the construction and association of each matrix element definition and interface to the {cepgen}`cepgen::proc::FortranFactorisedProcess` object.

````{toggle}
```{doxygenclass} cepgen::proc::FortranFactorisedProcess
:members:
```
````

In a later paragraph, this linking recipe will be described.

#### Output event kinematics

This common block lets CepGen access the whole event structure and kinematics information.
Beside the outgoing beam particles 4-momenta `px` and `py`, it contains the PDG id and 4-momentum of all central system particles in `pc`.

For this latter, a maximum multiplicity of 10 particles is handled by default in CepGen.

```fortran
common/evtkin/nout,ipdg,idum2,pc,px,py
integer nout,idum2,ipdg(10)
double precision pc(4,10),px(4),py(4)
```

Should this maximal value not be sufficient for your implementation purposes, please get in touch with us.

#### Process definition

This block specifies all useful run-level parameters, such as:

- `icontri`, the kinematics mode considered (`1` = elastic, `2-3` = single-dissociative, `4` = double-dissociative),
- `iflux1`, `iflux2`, the PDG identifier of the two incoming partons,
- `inp1`, `inp2`, the longitudinal beam momenta (in GeV/c, and per nucleon for heavy ions).

Additionally, for heavy ions initial states, the following parameters are used:

- `a_nuc1`, `a_nuc2`, the mass numbers of positive- and negative-z incoming beam particles,
- `z_nuc1`, `z_nuc2`, the atomic numbers of positive- and negative-z incoming beam particles.

```fortran
   common/genparams/icontri,idum1,iflux1,iflux2,
&     a_nuc1,z_nuc1,a_nuc2,z_nuc2,inp1,inp2
   integer icontri,idum1,iflux1,iflux2,
&     a_nuc1,z_nuc1,a_nuc2,z_nuc2
   double precision inp1,inp2
```

For increased modularity, a set of process parameters directly parsed from the input cards (see e.g. [the processParameters block](/cards-python.md#process-parameters)) may also be introduced.
At the Fortran process definition level, all parameters may be accessed through a set of interfacing functions:

```{doxygenfunction} cepgen_param_int_
```

```{doxygenfunction} cepgen_param_real_
```

````{note}
These latter may be translated into the following Fortran signature:

```fortran
external CepGen_param_int,CepGen_param_real
integer CepGen_param_int
double precision CepGen_param_real
```
````

Those two can be called from Fortran using e.g.

```fortran
integer ival
real*8 rval
! [...]
ival = CepGen_param_int('int_parameter', 0)      ! first argument is parameter name
rval = CepGen_param_real('real_parameter', 0.d0) ! second argument is default value
```

#### $k_{\rm T}$-factorisation kinematics

This common block holds the following $k_{\rm T}$-factorisation processes kinematics variables (generated and filled by the core CepGen instance):

- `q1t` and `q2t`, the 2-norm of transverse incoming parton virtualities,
- `phiq1t` and `phiq2t`, the equivalent azimutal angle $\phi$ of these virtualities,
- `y1` and `y2` the outgoing system particles’ rapidities,
- `ptdiff` and `phiptdiff` the 2-norm and azimutal angle of the outgoing system’s transverse momentum difference,
- `am_x` and `am_y` the dissociative outgoing beams’ invariant masses (or $m_p$ for elastic parton emission from proton).

```fortran
   common/ktkin/q1t,q2t,phiq1t,phiq2t,y1,y2,ptdiff,phiptdiff,
&     am_x,am_y
   double precision q1t,q2t,phiq1t,phiq2t,y1,y2,ptdiff,phiptdiff,
&     am_x,am_y
```

#### Phase space cuts

A limited set of pre-registered phase space cuts (one boolean switch, a lower and an upper value to apply) may be found in this interfacing library, such as:

- single particles $\pt$, energy, pseudo-rapidity $\eta$,
- central system invariant mass, $\pt$,
- central system correlations: $\Delta y$.

```fortran
   common/kincuts/ipt,iene,ieta,iinvm,iptsum,idely,
&     pt_min,pt_max,ene_min,ene_max,eta_min,eta_max,
&     invm_min,invm_max,ptsum_min,ptsum_max,
&     dely_min,dely_max
   logical ipt,iene,ieta,iinvm,iptsum,idely
   double precision pt_min,pt_max,ene_min,ene_max,eta_min,eta_max,
&     invm_min,invm_max,ptsum_min,ptsum_max,
&     dely_min,dely_max
```

Should this collection not be sufficient for your purposes, please contact us.

#### Physics constants

This block introduces all useful and standard physical constants in double precision to help the process definition: $m_p$, or $\pi$.

```fortran
common/constants/am_p,pi
double precision am_p,pi
```

```{important}
The GeV²/barn conversion factor, formerly stored in the `units` variable, was dropped from this block in version 1.3.0, as it is now accounted for by the base process object.
If your process defines its own copy of this latter (instead of including `CepGen/Process/Fortran/KTBlocks.inc`), please ensure it is updated accordingly.
```

#### Matrix element definition

The core definition of your process is to be implemented within a new `.f` file, stored either in the `CepGenProcesses/` directory of the CepGen sources, or in the `src/` directory of [the template repository](https://github.com/cepgen/CepGenFortranProcessExample) quoted above.

Currently, the only following Fortran process is defined in the core library: [`nucl_to_ff`](https://github.com/cepgen/cepgen/blob/main/CepGenProcesses/nucl_to_ff.f), the Fortran counterpart of the `pptoff` process.

For illustration in this documentation page, we will be using a dummy process name, such as `dummy_f77_process`.
For the sake of simplicity in your processes definition bookkeeping we suggest you to match the filename to the matrix element weighting function name.
In our example, this corresponds to `dummy_f77_process.f`

We expect your weighting function to follow the C-equivalent signature:

```c
double dummy_f77_process_(void);
```

This might get translated, for instance, into the following skeleton (here using the fixed form Fortran coding convention):

```fortran
      function dummy_f77_process()
      implicit none
      double precision dummy_f77_process
      include 'CepGen/Process/Fortran/KTBlocks.inc'

      dummy_f77_process = 0.d0
!     [...] matrix element computation, and filling of the evtkin block
      end
```

With all common blocks described above defined through the include statement.

#### Helper tools

To ease the work of the process developer, we provide utilitaries for the evaluation of unintegrated parton fluxes and other physics quantities through the CepGen core C++ library methods.
The external methods exposed to the Fortran process through the include statement above are:

```{doxygenfunction} cepgen_kt_flux_
```

```{doxygenfunction} cepgen_kt_flux_hi_
```

```{doxygenfunction} cepgen_particle_charge_
```

```{doxygenfunction} cepgen_particle_mass_
```

```{doxygenfunction} cepgen_particle_colour_
```

These can be translated in the following Fortran subroutines/functions definitions:

```fortran
external CepGen_kT_flux,CepGen_kT_flux_HI
double precision CepGen_kT_flux,CepGen_kT_flux_HI
external CepGen_particle_charge,CepGen_particle_mass
double precision CepGen_particle_charge,CepGen_particle_mass
external CepGen_particle_colour
double precision CepGen_particle_colour
```

Additionally, the electromagnetic and strong couplings evolution algorithms can be evaluated at a given scale $Q$ through the `CepGen_alphaEM`, and `CepGen_alphaS` functions.
These take as arguments the name of the [$\alpha_{\rm EM}$](/raw-modules.md#alphaem) or [$\alpha_{\rm S}$](/raw-modules.md#alphas) modelling, and this scale (in GeV):

```fortran
alpha = CepGen_alphaS('pegasus', q)
```

#### Overall linking

To interface your process to CepGen, edit the `ProcessesWrapper.cpp` file (either in the `CepGenProcesses/` directory, or in the template repository) to link your function implementation to the processes module.

The following macro is used to declare the function name and link it to CepGen.

```{doxygendefine} REGISTER_FORTRAN_PROCESS
```

```{note}
No single, nor double trailing underscore (\_) is required for this name registration.
```

For our example, this becomes:

```C
REGISTER_FORTRAN_PROCESS(my_dummy_process,
                         "this process is only for illustration purposes",
                         dummy_f77_process);
```

Or, following this nomenclature:

- the first argument corresponds to the process name (i.e. may be used with the my_dummy_process string in steering cards),
- the second one is a one-line, human-readable process description that will be shown at the run start,
- the third argument is the function name as defined above.

For this version, the following process is already registered:

```cpp
REGISTER_FORTRAN_PROCESS(pptoff_f77, "(p/A)(p/A) ↝ (g/γ)γ → f⁺f¯", nucl_to_ff);
```
