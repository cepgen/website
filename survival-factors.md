(survival-factors)=

# Gap survival factors

```{versionadded} 1.4.0
```

In hadron-hadron collisions, additional soft interactions between the two beam particles may spoil the exclusivity of the final state.
This effect is commonly accounted for through a (soft) gap survival factor $S^2$, rescaling the process cross section by the probability for such a rescattering not to occur.
In lepton-hadron collisions, a similar suppression arises when the two-photon interaction takes place inside the hadron, which may then break up (see the [`leptonHadron` modelling](#lepton-hadron) below).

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

(lepton-hadron)=

## Lepton-proton collisions

```{note}
This modelling is neither part of a CepGen release, nor of its `main` development branch yet. It is still [under development](https://github.com/cepgen/cepgen/pull/173), and may change before its inclusion.
```

The `leptonHadron` module, part of the core library, handles the two-photon processes with one lepton and one proton beam, in any order.
As the lepton does not interact strongly, the proton is only assumed to break up if the two-photon interaction takes place within its radius $R$.
The survival factor is hence the fraction of the proton photon flux found outside this hard sphere:

```{math}
S^2(\xi) = 1-\frac{\int_{b<R}\mathrm d^2b~N(\xi,b)}{\int\mathrm d^2b~N(\xi,b)},
```

with $b$ the distance to the centre of the proton in the transverse plane, and $\xi=xm_p$ for a photon carrying a fraction $x$ of the proton momentum.
The flux $N(\xi,b)\propto A^2(\xi,b)$ is derived from the photon field amplitude {cite}`Shao:2022cly`

```{math}
A(\xi,b) = \int\mathrm dk~\frac{k^2 F(k^2+\xi^2)}{k^2+\xi^2}~J_1(bk),
\quad\text{with}\quad
F(q^2) = \left(1+\frac{q^2}{\Lambda^2}\right)^{-2},
```

known in closed form for this dipole form factor: a single one-dimensional integral is thus evaluated for each phase space point, without any interpolation grid.
With the default parameters, $S^2$ decreases from about 0.94 for $x=10^{-3}$, to 0.89 for $x=10^{-2}$, and 0.69 for $x=0.1$.

It can be steered through the following parameters:

- `radius` (float): hard-sphere radius $R$ of the proton, in metres (default: $0.841\times 10^{-15}$, i.e. 0.841 fm) ;
- `lambda2` (float): scale $\Lambda^2$ of the dipole form factor (default: 0.71 GeV²) ;
- `ktDependent` (bool): account for the [transverse momentum of the outgoing proton](#lepton-hadron-kt) (disabled by default) ;
- `integrator` ({cepgen}`cepgen::ParametersList`): one-dimensional [integration algorithm](/integrators.md) (default: `gsl`).

For instance, for the LPAIR process in ep collisions (see the [full steering card](https://github.com/cepgen/cepgen/blob/main/Cards/lpair_ep_cfg.py), in which this factor is commented out):

```python
process = cepgen.Module('lpair',
    processParameters = cepgen.Parameters(
        mode = cepgen.ProcessMode.ElasticElastic,
        pair = PDG.muon,
        survivalFactor = cepgen.Module('leptonHadron'),
    ),
    # [...]
)
```

The same `survivalFactor` attribute can be used for all [factorised processes](/processes-factorised.md), as in [this other example](https://github.com/cepgen/cepgen/blob/main/Cards/eptoll_cfg.py).

```{note}
Only proton beams are supported on the hadron side: the run is aborted for heavy ions, or hadron-hadron collisions.
No correction is applied ($S^2=1$) for lepton-lepton collisions.

This modelling relies on the elastic form factor of the proton, and is therefore meant for its elastic photon emission. This is not checked at run time.
```

(lepton-hadron-kt)=

### Transverse momentum dependence

If `ktDependent` is enabled, the hard sphere is applied to the photon field amplitude instead of its flux.
The survival factor then also depends on the transverse momentum $q_{\rm T}$ of the outgoing proton:

```{math}
S^2(\xi,q_{\rm T}) = \left[1-\frac{\int_{b<R}\mathrm db~b\,J_1(q_{\rm T}b)\,A(\xi,b)}{\tilde A(\xi,q_{\rm T})}\right]^2,
\quad\text{with}\quad
\tilde A(\xi,q_{\rm T}) = \frac{q_{\rm T}\,F(q_{\rm T}^2+\xi^2)}{q_{\rm T}^2+\xi^2}.
```

Its flux-weighted average over $q_{\rm T}$ is equal to the $S^2(\xi)$ value given above: this option modifies the shape of the distributions, rather than the overall suppression.

```{important}
- This factor may locally exceed 1 at large $q_{\rm T}$, in which case the warning mentioned at the top of this page is displayed.
- It requires the photons to carry a transverse momentum, i.e. the LPAIR process, or a [$\kt$-factorised](/processes-factorised.md) one. With a collinear parton emission, $q_{\rm T}=0$ and no suppression is applied.
```
