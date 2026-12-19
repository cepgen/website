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
This latter is built along with the `CepGenPython` add-on if [pybind11](https://pybind11.readthedocs.io) is found on your system.
The installation path of the CepGen libraries has to be part of your `PYTHONPATH`.

For instance, to evaluate the Suri-Yennie structure functions, and the standard dipole form factors:

```python
import pycepgen as cepgen

sf = cepgen.StructureFunctionsFactory.build('SuriYennie')
print(sf.F2(0.1, 10.), sf.FL(0.1, 10.))  # arguments are xbj, and Q^2 (in GeV^2)

ff = cepgen.FormFactorsFactory.build('StandardDipole')
print(ff(1.).GE, ff(1.).GM)  # argument is Q^2 (in GeV^2)
```

The following factories are exposed: `StructureFunctionsFactory`, `SigmaRatiosFactory`, `FormFactorsFactory`, `CollinearFluxFactory`, and `KTFluxFactory`.
For each of them, the list of modules handled is given by the `modules` attribute, and a description of their parameters by the `describe` method.

## User support

We can assist you in producing a packaged version, fitting to your event generation scheme.
Please [fill in an issue](https://github.com/cepgen/cepgen/issues/new) or contact us for more details.
