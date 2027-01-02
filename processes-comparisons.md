# Validation

The plots below are produced by the validation tests of the CepGen continuous integration, run for every change of its main branch, and are refreshed with every rebuild of this website.
Each of them compares the distributions of the central system obtained with several implementations of a same process, or with several modellings of its ingredients, one of them being taken as a reference.
Whenever available, the cross sections computed for each sample, and the $\chi^2$ tests of all distributions with respect to the reference sample, are also given.

Click on any plot to retrieve it in PDF format.

## $\ggll$ production in pp collisions

### $\kt$-factorised matrix elements and LPAIR

The [LPAIR](/processes-lpair.md) full matrix element is compared with the three [matrix element computation methods](processes-central.md#ggff-process) of the $\kt$-factorised `pptoff` process, and with the on-shell matrix element [written in Python](/processes-devel.md#python-interface) (`python` sample), at $\sqrt s$ = 14 TeV.

```{validation} comparison_dilepton_kt_
```

### Collinear factorisation

The [LPAIR](/processes-lpair.md) full matrix element is compared with the collinear on-shell `pptoff` process, with the same process generated through the [MadGraph5_aMC@NLO interface](/processes-madgraph.md), and with its on-shell matrix element [written in Python](/processes-devel.md#python-interface) (`python` sample), at $\sqrt s$ = 14 TeV.

```{validation} comparison_dilepton_coll_
```

## $\ggll$ production in ep collisions

Assuming a "LHeC-like" kinematics: $E_p$ = 7 TeV, $E_e$ = 50 GeV, minimum $p_{\rm T}$ of leptons at 2.5 GeV.

```{validation} comparison_dilepton_ep_kt_
```

## Elastic $\gamma\gamma$ productions for various beams

For each beams configuration (pp, pPb, PbPb, ep), and for lepton or $W$ boson pairs, the central system distributions are compared between [LPAIR](/processes-lpair.md) (for lepton pairs only), and the $\kt$-factorised processes run with several [unintegrated photon fluxes](/processes-factorised.md#parton-fluxes).

```{validation} comparison_pair_initial_states_
```

## Pomeron-induced quark pairs

The $\gamma\gamma$, $\gamma\Pom$, and $\Pom\Pom$ [productions of a quark pair](processes-central.md#pomeron-induced-ff) are compared over the same phase space.
As these are different processes, only the shapes of their distributions and their cross sections are compared, without any $\chi^2$ test.

```{validation} comparison_qq_pomeron_kt_
:no-chi2:
```

(validation-scalar-pairs)=

## Charged scalar pairs

The $\kt$-factorised [$\gg{S^+S^-}$ process](processes-central.md#ggss-process) is compared with the same process generated through the [MadGraph5_aMC@NLO interface](/processes-madgraph.md), with its `MSSM_SLHA2` model.

```{validation} comparison_slepton_kt_
```

## Light-by-light scattering

```{versionadded} 1.5.0
```

The elastic [$\gg{\gamma\gamma}$ process](processes-central.md#gggg-process) is compared for several beams configurations (pp, pPb, PbPb, ep) between its $\kt$-factorised version, used as a reference, and its collinear one (`pptopp:coll`), with the $\kt$-integrated versions of the same photon fluxes, and without any survival factor.
As collinear photons do not carry any transverse momentum, the transverse momentum and the acoplanarity of the photon pair are not expected to match.

```{validation} comparison_lightbylight_
```

## Anomalous $\gamma Z$ production

```{versionadded} 1.5.0
```

The elastic [$\gg{\gamma Z}$ process](processes-central.md#gggz-process) is compared for several beams configurations (pp, pPb, PbPb, ep) between its $\kt$-factorised version, used as a reference, and its collinear one (`pptogz:coll`), with a $\zeta=10^{-13}$ GeV¯⁴ coupling.
The collinear fluxes are the $\kt$-integrated versions of the fluxes used for the reference.
As collinear photons do not carry any transverse momentum, the transverse momentum and the acoplanarity of the $\gamma Z$ system are not expected to match.

```{validation} comparison_gammaz_
```

## Single scalar resonance

```{versionadded} 1.5.0
```

The $\kt$-factorised [$\gg{S}$ process](processes-central.md#ggs-process) is compared with the same process generated through the [MadGraph5_aMC@NLO interface](/processes-madgraph.md), with its `heft` effective model, for the elastic production of a 125 GeV Higgs boson in pp collisions at $\sqrt s$ = 14 TeV.

As `MG5_aMC` averages over the photons polarisations, it is to be compared with the unpolarised matrix element (`method:0`), used as a reference.
The matrix element for polarised photons (`method:1`) is expected to differ from both, in the distributions of the azimuthal angle between the photons, and of the resonance transverse momentum.

```{validation} comparison_higgs_
```

## TMDlib photon fluxes

The $\kt$-dependent photon densities provided through [TMDlib](https://tmdlib.hepforge.org/) are compared with the Budnev elastic and inelastic fluxes, and, in the collinear limit, with a collinear photon PDF.

```{validation} tmd_vs_budnev_
```

(validation-hadronisers)=

## Remnants fragmentation

The stable products of the dissociated proton are compared between all [hadronisers](/event-modifiers.md#hadronisers) interfaced to CepGen, for single-dissociative $\ggll$ events generated with [LPAIR](/processes-lpair.md) at $\sqrt s$ = 14 TeV (minimum muon $p_{\rm T}$ of 25 GeV, $|\eta|$ < 2.5).
All algorithms are run with their default parameters, except for the maximal lifetime of the hadrons decayed by `sherpa`, extended for $K^0_S$ and hyperons to be decayed by all of them.

As these fragmentation models are expected to differ, no $\chi^2$ test is performed.

```{validation} comparison_hadronisers_
```

## Other validations

```{validation-unlisted}
```
