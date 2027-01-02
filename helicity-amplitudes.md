(helicity-amplitudes)=

# Helicity amplitudes

```{versionadded} 1.4.0
```

The two-photon pair production [factorised processes](/processes-central.md) can compute their central $\gamma\gamma\to X\bar X$ matrix element from a set of helicity amplitudes $\mathcal M_{\lambda_1\lambda_2;\lambda_3\lambda_4}$, where $\lambda_{1,2}$ are the polarisation states of the two incoming photons, and $\lambda_{3,4}$ the helicities of the two outgoing particles.
This is achieved by selecting `method = 2` in the `processParameters` block, and is the default for the $\ggww$, $\gg{ZZ}$, $\gg{\gamma Z}$, and $\gg{\gamma\gamma}$ processes.

Separating the amplitudes from the processes kinematics allows to swap the underlying physics model (e.g. for the inclusion of anomalous couplings) without any change to the phase space or to the parton fluxes, and to select individual polarisation states of the outgoing particles.

## Squared matrix element

The squared matrix element is obtained by summing the squared amplitudes over the outgoing helicities selected by the user, with a treatment of the incoming photons depending on the [factorisation scheme](/processes-factorised.md):

- for $\kt$-factorised photons, each photon is linearly polarised along its own transverse momentum direction, and the amplitudes are evaluated for these two polarisation vectors, relative to the azimuthal angle of the outgoing pair. The resulting matrix element thus carries the azimuthal correlations between the photons and the central system ;
- for collinear photons, no transverse direction is privileged, and the squared amplitudes are averaged over the photons polarisation states.

The QED amplitudes are coupling-stripped, and multiplied by the $N_c\left(4\pi\alpha Q^2\right)^2$ factor of the produced particle, with the electromagnetic coupling evaluated at the same scale as for the on-shell matrix element.
The $W$, $Z$, $\gamma Z$, and $\gamma\gamma$ amplitudes already include their couplings.

(available-models)=

## Available models

The modelling is chosen through the `model` attribute of the `processParameters` block.
The following ones are currently handled:

- `fermionQED`, and `scalarQED` for the QED production of a pair of charged fermions, or scalars ;
- `standardModel` for the tree-level $\ggww$ production ;
- `W`, `Wbar`, `PhiW`, `PhiWbar`, `PhiB`, `PhiBbar`, `WB`, and `WbarB` for the anomalous $\ggww$ couplings described in {cite}`Nachtmann:2005en,Nachtmann:2005ep` ;
- `dim6EFTww`, and `dim6EFTzz` for the dimension-6 anomalous quartic gauge couplings ;
- `dim8EFTaz` for the dimension-8 anomalous $\gamma\gamma\gamma Z$ coupling ;
- `lightByLight` for the one-loop standard model $\gg{\gamma\gamma}$ scattering.

(anomalous-quartic-gauge-couplings)=

### Anomalous quartic gauge couplings

For the `dim6EFTww` and `dim6EFTzz` models, the couplings $a_0^{W/Z}/\Lambda^2$ and $a_C^{W/Z}/\Lambda^2$ (in GeV¯²) are respectively steered through the `a0w`/`a0z`, and `acw`/`acz` parameters.
In the $W^+W^-$ case, the `includeSM` boolean allows to switch on or off the standard model contribution, and its interference with the anomalous one.

(anomalous-aaaz-coupling)=

### Anomalous $\gamma\gamma\gamma Z$ coupling

```{versionadded} 1.5.0
```

The `dim8EFTaz` model, used by the [$\gg{\gamma Z}$ process](/processes-central.md#gggz-process), implements the two dimension-8 operators described in {cite}`Baldenegro:2017aqt`:

```{math}
\mathcal L = \zeta~F^{\mu\nu}F_{\mu\nu}F^{\rho\sigma}Z_{\rho\sigma}
+ \tilde\zeta~F^{\mu\nu}\tilde F_{\mu\nu}F^{\rho\sigma}\tilde Z_{\rho\sigma}.
```

The $\zeta$ and $\tilde\zeta$ couplings (in GeV¯⁴) are respectively steered through the `zeta` and `zetaTilde` parameters, both set to 0 by default.

### Form factors

For all these anomalous couplings models, a `formFactor` can additionally be specified to tame the growth of the anomalous amplitudes with the two-photon mass $W$. Two modellings are provided:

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

(light-by-light)=

### Light-by-light scattering

```{versionadded} 1.5.0
```

The `lightByLight` model, used by the [$\gg{\gamma\gamma}$ process](/processes-central.md#gggg-process), computes the one-loop standard model amplitudes for massive charged fermions, and $W$ bosons.
The underlying scalar integrals are translated from the [SuperChic](https://superchic.hepforge.org/) 5.7.3 implementation.

The content of the loops can be steered through two parameters:

- `fermions`: list of PDG identifiers of the fermions to account for (default: all charged leptons and quarks) ;
- `wLoop` (bool): account for the $W$ boson loop (enabled by default).

For instance, to only account for the $W$ boson loop:

```python
processParameters = cepgen.Parameters(
    mode = cepgen.ProcessMode.ElasticElastic,
    model = cepgen.Module('lightByLight', fermions = []),
)
```

Three additional parameters protect the calculation against large numerical cancellations, and do not need to be modified in most cases:

- `lowEnergyThreshold`: value of $\hat s/m^2$ below which the low-energy (Euler-Heisenberg) limit is used for a particle of mass $m$ in the loop (default: $10^{-2}$) ;
- `minAngle`: minimal value of $1-|\cos\theta|$ probed (default: $10^{-7}$) ;
- `minBeamRegion`: value of $|\hat t|/\hat s$ (or $|\hat u|/\hat s$) below which the helicity-flipping amplitudes are neglected, close to the beam direction (default: $5\times 10^{-4}$).

(polarisation-states)=

## Polarisation states

For the $\ggww$, $\gg{ZZ}$, and $\gg{\gamma Z}$ processes, the polarisation states of the two outgoing bosons can be selected through the `polarisationStates` attribute of the `processParameters` block, either as one of the integer modes described in [the $\ggww$ process section](/processes-central.md#ggww-process), or as a parameters block listing the helicities (`-1`, `0`, and `1`) to be summed for each boson through its `W1` and `W2` attributes.
For instance, to only account for the production of two longitudinally polarised $W$ bosons:

```python
processParameters = cepgen.Parameters(
    method = 2,
    polarisationStates = cepgen.Parameters(W1 = [0], W2 = [0]),
)
```

The helicity amplitudes method is also the only one supporting central systems made of two particles of different masses.
