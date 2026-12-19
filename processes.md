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

## Available processes

| Process                                           | Name                                       | Description                                                                 |
| ------------------------------------------------- | ------------------------------------------ | --------------------------------------------------------------------------- |
| [$\ggll$ (LPAIR)](/processes-lpair.md)            | [`lpair`](/raw-modules.md#proclpair)       | full $2\to4$ matrix element for the two-photon production of fermion pairs  |
| [$\ggff$](processes-central.md#ggff-process)      | [`pptoff`](/raw-modules.md#procpptoff)     | factorised production of charged fermion pairs (leptons, quarks, ...)       |
| [$\gg{S^+S^-}$](processes-central.md#ggss-process) | [`pptoss`](/raw-modules.md#procpptoss)    | factorised production of charged scalar pairs                               |
| [$\ggww$](processes-central.md#ggww-process)      | [`pptoww`](/raw-modules.md#procpptoww)     | factorised production of $W$ boson pairs                                    |
| [$\gg{ZZ}$](processes-central.md#ggzz-process)    | [`pptozz`](/raw-modules.md#procpptozz)     | factorised production of $Z$ boson pairs through anomalous couplings        |

These are organised in the following pages:

- the [LPAIR process](/processes-lpair.md), with its full matrix element and the numerical treatment of its phase space ;
- the [factorised processes](/processes-factorised.md), describing the collinear and $\kt$ factorisation schemes, the construction of their phase space, and the parton fluxes handled ;
- the [two-photon pair production processes](/processes-central.md) built on top of the latter, and their matrix elements.

```{toctree}
:hidden: true

processes-lpair
processes-factorised
processes-central
```

## Validation

A collection of comparisons between the various implementations of the $\ggll$ process may be found [here](/processes-comparisons.md).

## Other processes

The following processes are developed in separate repositories, and can be loaded at runtime [as any other add-on](/usage.md):

- the [diffractive vector meson production](/processes-diffvm.md), in [CepGenDiffVM](https://github.com/cepgen/CepGenDiffVM) ;
- any process generated through the [MadGraph5_aMC@NLO interface](/processes-madgraph.md).
