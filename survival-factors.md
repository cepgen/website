(survival-factors)=

# Gap survival factors

```{versionadded} 1.4.0
```

In hadron-hadron collisions, additional soft interactions between the two beam particles may spoil the exclusivity of the final state.
This effect is commonly accounted for through a (soft) gap survival factor $S^2$, rescaling the process cross section by the probability for such a rescattering not to occur.

Several modellings of this factor are provided in the core library, or through external add-ons.
They are all derived from a common {cepgen}`cepgen::SurvivalFactor` object, described below:

```{doxygenclass} cepgen::SurvivalFactor
:outline:
```

Detailed description

````{toggle}
```{doxygenclass} cepgen::SurvivalFactor
:members:
:no-link:
```
````

A full list of the modellings and their parameters can be found [here](/raw-modules.md#surv).

As this factor is evaluated once per phase space point, at the integrand level, it is accounted for in both the cross section and the events kinematics.
It is computed before any of the [event modification algorithms](/event-modifiers.md) is launched.

```{note}
Values outside the $[0, 1]$ range are not prevented, but a warning is displayed the first time one is computed.
```

## Usage

The survival factor can be specified for any process, in the [`process.processParameters` block](/cards-python.md#process-parameters) of the Python steering cards.
By default, no factor is applied.

For instance, for a constant factor, independent of the event kinematics:

```python
process = cepgen.Module('lpair',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.ElasticElastic,
        pair = PDG.muon,
        survivalFactor = cepgen.Module('constant', value = 0.9),
    ),
    # [...]
)
```

______________________________________________________________________

## Functional expression

The `functional` module allows to define this factor as a mathematical expression of one or several event-level quantities.
The following parameters are to be steered by the end user:

- `variables`: list of variables used in the expression, following the [string-based event accessors](/event.md#event-browser) conventions,
- `expression`: mathematical expression of the survival factor,
- `functionalEngine`: [functional parser](/raw-modules.md#func) to be used. By default, the `root` one is chosen, hence requiring the `CepGenRoot` add-on to be loaded.

For instance, for an (arbitrary) exponential dependence on the two-parton mass:

```python
survivalFactor = cepgen.Module('functional',
    variables = ['m(4)'],
    expression = 'exp(-0.002*m(4))',
    functionalEngine = 'python',
)
```

## Grid interpolation

Whenever this factor is computed by an external tool, its values can be interpolated from a grid in one to five dimensions, using the `grid1D`, ..., `grid5D` modules.
The following parameters are to be steered by the end user:

- `path`: path to the grid file,
- `variables`: list of variables the grid depends on, following the same conventions as above,
- `fallback`: survival factor modelling to be used outside the range covered by the grid. If unspecified, the value at the closest boundary is used,
- `energyTolerance`: maximal relative difference between the beams and grid centre-of-mass energies.

The grid file is a simple text file with one point per line: all coordinates, followed by the value of the survival factor, separated by spaces.
Comments are introduced by a `#`, and an optional `#@ sqrtS` line specifies the centre-of-mass energy (in GeV) for which this grid was computed, to be checked against this run's beams energies.
For instance, the following one-dimensional grid:

```
#@ sqrtS 13000
# m(gg)  S2
10.      0.95
100.     0.90
500.     0.82
1000.    0.75
2000.    0.60
```

can be used with

```python
survivalFactor = cepgen.Module('grid1D',
    path = 'survival_vs_mgg.dat',
    variables = ['m(4)'],
)
```

## gamma-UPC

The `gammaUPC` module, provided by the `CepGenGammaUPC` add-on, computes the beam-beam non-overlap correction from the two-photon fluxes of the [gamma-UPC](https://www.lpthe.jussieu.fr/~hshao/gammaupc.html) library, for proton-proton, proton-ion, and ion-ion collisions.

It is designed to be used in combination with the `gammaUPC` single-beam [collinear flux](/processes-factorised.md#collinear-fluxes), as illustrated in [this steering card](https://github.com/cepgen/cepgen/blob/main/Cards/pptoll_coll_gammaUPC_cfg.py).
