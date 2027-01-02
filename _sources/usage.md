# General usage

The installation guide for the library and general examples may be found [here](/install.md).

Several tools are shipped to ease the user interaction with the library.
All of these can be compiled (after the `CMake` environment is set as described [here](/install.md)) through a simple `make <tool_name>`.
The associated **output executable** may then be found in your `build/bin/` directory.
Conventionally, a `make install` command can be run, either as administrator to install these system-wise, or locally by overriding the `CMAKE_INSTALL_PREFIX` environment variable.

For instance, one may find the following:

- `cepgen` (see [here](https://github.com/cepgen/cepgen/blob/main/src/cepgen.cc)) is the main CepGen executable.
  It allows computing the **process cross section** and launching an **events generation**.
  According to the steering card content, the events may or may not be stored on disk after production.
  For instance, in [the LPAIR process Python steering card](https://github.com/cepgen/cepgen/blob/main/Cards/lpair_cfg.py), the event content is printed on screen by the `dump` module every 10'000 generations.

  A few extra arguments can be passed through the command line. As for other utilitaries, these are generally documented adding the `-h`, or `--help` flag after the command name.
  Beside this "help" flag a few additional "standard" flags are handled, i.e.

  - `-d` or `--debug` turns on the verbose mode, and produces *a lot* of useful debugging information
  - `-v` or `--version` shows the compiled CepGen version tag and returns.

  For the `cepgen` executable, one also finds:

  - `-i` or `--config` allows to provide the input steering card path,
  - `-n` or `--num-events` lets the user override the number of events to be generated,
  - `-o` or `--output` allows to define a semicolon-separated list of output modules names to which events shall be fed (with standard parameters values)

  In addition, the following flag is useful:

  - `-a` or `--add-ons`, to specify a semicolon-separated list of shared libraries to load at the runtime.
    For instance, it allows to load new processes generated and pre-compiled externally.

  As `;` is a special character for most shells, these lists have to be protected by quotes, e.g. `cepgen -i card_cfg.py -o "dump;vars"`.

  Finally, the `-l` or `--list-modules` flag allows to dump a list of modules (output, event modification, drawing, functional parser, ...) accessible in the runtime environment after the loading of the various shared libraries.

- `cepgenDescribeModules` gives a user-readable description of one, or all modules defined in the runtime environment. By default, it produces a complete list of all modules, similar to the one given in [this raw list](/raw-modules.md).
  This latter can be restricted to a set of categories or modules using the `-C`/`--categories`, and `-m`/`--modules` flags respectively.

- `cepgenScan` computes the cross section for a set of values of one of the process parameters, or kinematic cuts.

- `cepgenCardsConverter` and `cepgenEventConverter` allow to translate a steering card, or an events sample, from one format to another.

- `cepgenPlotXXX` is a collection of tools to draw the various physics modellings handled by CepGen (form and structure functions, parton fluxes, couplings evolution, ...).

(events-generation)=

## Events generation

Once the process cross section is computed, unweighted events are by default generated using a grid-optimised algorithm.
Other algorithms may be steered through the `worker` attribute of the [`generator` block](/cards-python.md); all modules handled are listed [here](/raw-modules.md#evtgen).

```{versionadded} 1.4.0
```

Events can now be generated **on multiple threads**, their number being steered by the `numThreads` attribute (`NTHR` for the LPAIR-like cards).
If one of the modules used in the run cannot be shared between several threads (as for most of the Fortran-based algorithms), a warning is displayed and the generation falls back to a single thread.

A `weighted` worker is also provided, to store all events along with their weight instead of unweighting them:

```python
from Config.generator_cfi import generator as _gen

generator = _gen.clone(
    numEvents = 10000,
    numThreads = 4,
    worker = cepgen.Module('weighted'),
)
```

These weights are normalised to a unit mean value, and propagated to all [output formats](/output-formats.md) supporting them.

## Steering

We suggest you to use CepGen through the main executable, in combination with the various **steering modules** available.
These are, to explicitly name a few,

- Python, [structured configurations](/cards-python.md)
- [LPAIR-like steering cards](/cards-lpair.md)
- JSON, XML, INFO-formatted configurations, as handled by the [Boost.PropertyTree](https://www.boost.org/doc/libs/release/doc/html/property_tree.html) serialisation library (requires `CepGenBoost` to be loaded).

(pycepgen)=

## Python module

```{versionchanged} 1.4.0
This module was previously provided by the `CepGenBoost` add-on.
```

In addition to the steering cards described above, a few of the CepGen modellings can be directly accessed from Python through the `pycepgen` module.
This latter is built along with the `CepGenPython` add-on, and installed in the `lib/pythonX.Y/site-packages` directory of your installation path (or `lib64/pythonX.Y/site-packages`, depending on your system).
If CepGen is installed in a location not scanned by your Python interpreter, this directory has to be added to your `PYTHONPATH`:

```sh
export PYTHONPATH=/path/to/install/lib/pythonX.Y/site-packages:$PYTHONPATH
```

Another directory can be chosen when [building CepGen from its sources](/install.md#installation-from-sources), through the `CEPGEN_INSTALL_PYTHONDIR` CMake variable (either absolute, or relative to the installation prefix).
This is not needed for the steering cards run through the CepGen executables, where the module is always available.

For instance, to evaluate the Suri-Yennie structure functions, and the standard dipole form factors:

```python
import pycepgen as cepgen

sf = cepgen.StructureFunctions.build('SuriYennie')
print(sf.F2(0.1, 10.), sf.FL(0.1, 10.))  # arguments are xbj, and Q^2 (in GeV^2)

ff = cepgen.FormFactors.build('StandardDipole', {'scale': 0.5})
print(ff(1.).GE, ff(1.).GM)  # argument is Q^2 (in GeV^2)
```

### Modules builders

The following builders are exposed, each of them giving access to all modules of one [modules family](/raw-modules.md):

| Builder               | Modules family                                                          | Built object methods                                              |
| --------------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------------- |
| `StructureFunctions`  | [structure functions](/structure-functions.md)                          | `F2(xbj, Q2)`, `FL(xbj, Q2)`, `F1(xbj, Q2)`                       |
| `SigmaRatios`         | [$\sigma_L/\sigma_T$ ratios](/raw-modules.md#sigrat)                    | `(xbj, Q2)`, returning a `(ratio, uncertainty)` tuple             |
| `FormFactors`         | [form factors](/raw-modules.md#formfac)                                 | `(Q2)`, returning the `FE`, `FM`, `GE`, and `GM` values           |
| `CollinearFluxes`     | [collinear parton fluxes](/processes-factorised.md#collinear-fluxes)    | `fluxQ2(x, Q2)`, `fluxMX2(x, MX2)`                                |
| `KTFluxes`            | [$\kt$-dependent parton fluxes](/processes-factorised.md#parton-fluxes) | `fluxQ2(x, kt2, Q2)`, `fluxMX2(x, kt2, MX2)`                      |

All builders share the same interface:

- `build(...)` builds a module, either from its name, or from its integer index, with an optional dictionary of parameters (e.g. `build('StandardDipole', {'scale': 0.5})`, or `build(name='StandardDipole', params={'scale': 0.5})`).
  The module may equivalently be built from a single dictionary, holding its name as the `mod_name` key (e.g. `build({'mod_name': 'StandardDipole', 'scale': 0.5})`) ;
- `modules` gives the list of all modules names handled ;
- `describe(...)` gives a human-readable description of a module and its parameters, from its name or index.

Each built object further exposes its `name`, and its full set of `parameters`, as a dictionary which can also be modified to re-steer it.
The parton fluxes also provide their `partonPdgId`, and whether they are `fragmenting`, or `ktFactorised`.

The `FactorisedProcess` base class also allows to [define a factorised process in Python](/processes-devel.md#python-interface), integrated and generated by CepGen.

The properties of all particles known to CepGen are finally reachable through the `PDG` object, and its `mass`, `width`, `charge`, and `colours` methods (e.g. `cepgen.PDG.mass(13)` for the muon mass, in GeV).

Errors raised by CepGen (e.g. an unknown module name, or invalid parameters) are translated into Python `RuntimeError` exceptions, which can be caught without terminating the Python session.

```{important}
The builders were previously exposed with a `Factory` suffix (e.g. `StructureFunctionsFactory`, `FormFactorsFactory`, `CollinearFluxFactory`, or `KTFluxFactory`), now dropped.
The parton fluxes ones are also renamed in the plural form (`CollinearFluxes`, and `KTFluxes`), and the values returned by the form factors evaluation are now of `FormFactorsValues` type.
```

## User support

We can assist you in producing a packaged version, fitting to your event generation scheme.
Please [fill in an issue](https://github.com/cepgen/cepgen/issues/new) or contact us for more details.
