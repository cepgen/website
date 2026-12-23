"""Sphinx extension rendering the CepGen validation plots.

The plots are produced by the ``validation_*`` tests of the CepGen build, and retrieved from its ``validation-env``
artifact into ``_static/validation`` (see the documentation workflow).

Two directives are provided:

``validation``
    renders all plots of one validation test, from the prefix of their file names, e.g.::

        ```{validation} comparison_qq_pomeron_kt_
        :collapsed:
        ```

    Whenever the test produces a ``<prefix>manifest.json`` file, its title, samples (with their cross sections), plots
    captions, and chi^2 tests are used. Otherwise, the plots are found from their file names. Tests producing several
    sets of plots (e.g. one per initial state) are split into one block per set.

``validation-unlisted``
    renders all sets of plots not already shown by a ``validation`` directive anywhere in the documentation, so that
    the plots of new validation tests are always published.
"""

import html
import json
import os
import re

from docutils import nodes
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective

logger = logging.getLogger(__name__)

STATIC_SUBDIR = os.path.join('_static', 'validation')

# human-readable captions of the distributions booked by the CepGen validation tests (fallback without manifest)
KNOWN_CAPTIONS = {
    'invmass': 'Central system invariant mass',
    'ptpair': 'Central system transverse momentum',
    'ypair': 'Central system rapidity',
    'acop': r'Acoplanarity \(1-|\Delta\phi/\pi|\)',
    'mx': 'Diffractive mass (dissociative cases)',
    'ptlead': 'Leading particle transverse momentum',
    'ptsublead': 'Subleading particle transverse momentum',
    'etalead': r'Leading particle pseudorapidity \(\eta\)',
    'etasublead': r'Subleading particle pseudorapidity \(\eta\)',
}
PLOTS_ORDER = list(KNOWN_CAPTIONS)


def _latex_to_mathjax(text):
    """Convert $...$ inline formulas into MathJax-processed \\(...\\) delimiters

    Superscripts and subscripts written outside of any formula (e.g. "SD^{+}", as in ROOT's TLatex syntax) are also
    converted into formulas.
    """
    parts = re.split(r'(\$[^$]+\$)', text)
    for i, part in enumerate(parts):
        if part.startswith('$') and part.endswith('$') and len(part) > 1:
            parts[i] = r'\(' + part[1:-1] + r'\)'
        else:
            parts[i] = re.sub(r'([A-Za-z]+)((?:[\^_]\{[^}]*\})+)', r'\\(\\mathrm{\1}\2\\)', part)
    return ''.join(parts)


def _static_dir(env):
    return os.path.join(env.srcdir, STATIC_SUBDIR)


def _list_files(env):
    try:
        return sorted(os.listdir(_static_dir(env)))
    except FileNotFoundError:
        return []


def _groups(env, prefix):
    """All sets of plots whose file names start with a prefix, as {set prefix: {plot name: file stem}}"""
    groups = {}
    for name in _list_files(env):
        stem, ext = os.path.splitext(name)
        if ext != '.png' or not stem.startswith(prefix):
            continue
        # a manifest, or a summary table, defines its own set of plots
        owner = max((p for p in _set_prefixes(env) if stem.startswith(p) and p.startswith(prefix)), key=len,
                    default=None)
        if owner:
            groups.setdefault(owner, {})[stem[len(owner):]] = stem
            continue
        set_prefix, _, plot = stem.rpartition('_')
        if prefix and (not set_prefix or plot not in KNOWN_CAPTIONS):  # free-form plot name (e.g. "ratio_map_mu1")
            set_prefix, plot = prefix.rstrip('_'), stem[len(prefix):]
        groups.setdefault(set_prefix + '_', {})[plot] = stem
    return groups


def _set_prefixes(env):
    """File name prefixes of the sets of plots described by a manifest, or accompanied by a summary table"""
    return [n[:-len(suffix)] for n in _list_files(env) for suffix in ('manifest.json', 'summary.txt')
            if n.endswith(suffix)]


def _load_json(env, name):
    path = os.path.join(_static_dir(env), name)
    if not os.path.exists(path):
        return None
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError) as err:
        logger.warning(f'Failed to parse the validation file "{name}": {err}')
        return None


def _figure(stem, caption, files):
    png = f'{STATIC_SUBDIR}/{stem}.png'.replace(os.sep, '/')
    pdf_name = f'{stem}.pdf'
    link = f'{STATIC_SUBDIR}/{pdf_name}'.replace(os.sep, '/') if pdf_name in files else png
    return (f'<figure class="cg-validation-plot"><a href="{link}"><img src="{png}" loading="lazy" '
            f'alt="{html.escape(caption, quote=True)}"></a><figcaption>{caption}</figcaption></figure>')


def _chi2_table(manifest, threshold):
    reference = manifest.get('reference', '')
    rows = []
    for plot in manifest.get('plots', []):
        for sample, test in (plot.get('chi2') or {}).items():
            chi2, ndf = test.get('chi2'), test.get('ndf') or 0
            if chi2 is None or ndf == 0:
                value, flag = 'n/a', ''
            else:
                value = f'{chi2:.3g}/{ndf} = {chi2 / ndf:.2f}'
                flag = ' class="cg-validation-warning"' if chi2 / ndf > threshold else ''
            rows.append(f'<tr{flag}><td>{_latex_to_mathjax(html.escape(plot.get("label") or plot["name"]))}</td>'
                        f'<td>{_latex_to_mathjax(html.escape(sample))}</td><td>{value}</td></tr>')
    if not rows:
        return ''
    return ('<details class="cg-validation-chi2"><summary>\\(\\chi^2\\) tests with respect to '
            f'<em>{_latex_to_mathjax(html.escape(reference))}</em> (values above {threshold:g} per degree of freedom highlighted)</summary>'
            '<table><thead><tr><th>Distribution</th><th>Sample</th><th>\\(\\chi^2\\)/ndf</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></details>')


def _render_set(env, set_prefix, plots, files, threshold, chi2=True):
    """HTML block for one set of plots"""
    manifest = _load_json(env, set_prefix + 'manifest.json')
    parts = []
    if manifest:
        if manifest.get('title'):
            parts.append(f'<p class="cg-validation-title">{_latex_to_mathjax(html.escape(manifest["title"]))}</p>')
        samples = manifest.get('samples', [])
        if samples:
            rows = ''.join(
                f'<tr><td>{_latex_to_mathjax(html.escape(s["name"]))}{" (reference)" if s["name"] == manifest.get("reference") else ""}'
                f'</td><td>{s["xsec"]:.5g} ± {s["xsecUncertainty"]:.2g}</td></tr>'
                for s in samples if s.get('xsec') is not None)
            parts.append('<table class="cg-validation-samples"><thead><tr><th>Sample</th><th>Cross section (pb)</th>'
                         f'</tr></thead><tbody>{rows}</tbody></table>')
        captions = {p['name']: p.get('label') or p['name'] for p in manifest.get('plots', [])}
        order = [p['name'] for p in manifest.get('plots', [])]
    else:
        title = set_prefix.rstrip('_').replace('comparison_', '').replace('_', ' ')
        parts.append(f'<p class="cg-validation-title">{html.escape(title)}</p>')
        captions, order = {}, PLOTS_ORDER
    names = sorted(plots, key=lambda n: (order.index(n) if n in order else len(order), n))
    figures = ''.join(
        _figure(plots[n], _latex_to_mathjax(html.escape(captions.get(n) or KNOWN_CAPTIONS.get(n) or n.replace('_', ' '))),
                files) for n in names)
    parts.append(f'<div class="cg-validation-grid">{figures}</div>')
    if manifest and chi2:
        parts.append(_chi2_table(manifest, threshold))
    summary = set_prefix + 'summary.txt'
    if summary in files:
        with open(os.path.join(_static_dir(env), summary)) as f:
            parts.append('<details class="cg-validation-summary"><summary>Summary table</summary>'
                         f'<pre>{html.escape(f.read())}</pre></details>')
    return f'<div class="cg-validation-set mathjax_process">{"".join(parts)}</div>'


def _provenance(env):
    run = _load_json(env, 'run.json')
    if not run:
        return ''
    commit = run.get('commit', '')
    items = []
    if commit:
        items.append(f'CepGen <a href="https://github.com/cepgen/cepgen/commit/{commit}"><code>{commit[:8]}</code></a>')
    if run.get('runId'):
        items.append(f'<a href="https://github.com/cepgen/cepgen/actions/runs/{run["runId"]}">CI run</a>')
    if run.get('date'):
        items.append(html.escape(run['date']))
    return f'<p class="cg-validation-provenance">Produced by {", ".join(items)}.</p>' if items else ''


def _render(env, prefix, collapsed, threshold, title=None, chi2=True):
    files = _list_files(env)
    groups = _groups(env, prefix)
    if not groups:
        if collapsed:  # embedded block on a documentation page: simply omitted
            logger.info(f'No validation plots found for "{prefix}"; block omitted', location=env.docname)
            return ''
        logger.warning(f'No validation plots found for "{prefix}" in {STATIC_SUBDIR}', location=env.docname)
        return ('<div class="admonition warning"><p class="admonition-title">Not available</p>'
                f'<p>The <code>{html.escape(prefix)}</code> validation plots are not part of this build.</p></div>')
    body = _provenance(env) + ''.join(_render_set(env, p, groups[p], files, threshold, chi2) for p in sorted(groups))
    if collapsed:
        label = html.escape(title or 'Validation plots')
        return f'<details class="cg-validation"><summary>{label}</summary>{body}</details>'
    return f'<div class="cg-validation">{body}</div>'


class ValidationDirective(SphinxDirective):
    required_arguments = 1
    option_spec = {
        'collapsed': lambda arg: True,
        'title': lambda arg: arg,
        'threshold': float,
        'no-chi2': lambda arg: True,
    }

    def run(self):
        prefix = self.arguments[0]
        env = self.env
        if not hasattr(env, 'cepgen_validation_used'):
            env.cepgen_validation_used = {}
        env.cepgen_validation_used.setdefault(env.docname, set()).add(prefix)
        for name in _list_files(env):  # rebuild this page whenever the plots change
            env.note_dependency(os.path.join(_static_dir(env), name))
        content = _render(env, prefix, 'collapsed' in self.options, self.options.get('threshold', 3.),
                          self.options.get('title'), chi2='no-chi2' not in self.options)
        return [nodes.raw('', content, format='html')]


class unlisted_validation(nodes.General, nodes.Element):
    pass


class UnlistedValidationDirective(SphinxDirective):
    def run(self):
        return [unlisted_validation('')]


def _fill_unlisted(app, doctree, docname):
    env = app.env
    used = set().union(*getattr(env, 'cepgen_validation_used', {}).values())
    for node in doctree.findall(unlisted_validation):
        unlisted = sorted(p for p in _groups(env, '')
                          if not any(p.startswith(u) for u in used))
        content = ''.join(
            f'<h3>{html.escape(p.rstrip("_").replace("comparison_", "").replace("_", " "))}</h3>'
            + _render(env, p, False, 3.) for p in unlisted)
        node.replace_self(nodes.raw('', content, format='html') if content else nodes.paragraph(
            text='All validation plots are shown in the sections above.'))


def _purge(app, env, docname):
    getattr(env, 'cepgen_validation_used', {}).pop(docname, None)


def _merge(app, env, docnames, other):
    if not hasattr(env, 'cepgen_validation_used'):
        env.cepgen_validation_used = {}
    env.cepgen_validation_used.update(getattr(other, 'cepgen_validation_used', {}))


def setup(app):
    app.add_directive('validation', ValidationDirective)
    app.add_directive('validation-unlisted', UnlistedValidationDirective)
    app.add_node(unlisted_validation)
    app.connect('doctree-resolved', _fill_unlisted)
    app.connect('env-purge-doc', _purge)
    app.connect('env-merge-info', _merge)
    return {'version': '0.1', 'parallel_read_safe': True, 'parallel_write_safe': True}
