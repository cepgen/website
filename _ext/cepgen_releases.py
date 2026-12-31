"""Sphinx extension adapting the documentation to the list of CepGen releases published on GitHub.

- The ``versionadded``, ``versionchanged``, ``versionremoved``, and ``deprecated`` directives are used as usual, with the
  version in which the feature is expected. As long as this version is more recent than the latest release, the feature
  is described as part of the ``main`` development branch instead.
- The pre-releases listed by the ``changelog`` directive are grouped into blocks collapsed by default.

If the list of releases cannot be retrieved (e.g. offline build), a warning is issued, and both are left unchanged.
"""

import itertools
import json
import re
import urllib.request

from docutils import nodes
from sphinx.domains.changeset import VersionChange
from sphinx.util import logging
from sphinx_github_changelog.changelog import ChangelogDirective

logger = logging.getLogger(__name__)

RELEASES_URL = 'https://api.github.com/repos/cepgen/cepgen/releases?per_page=100'

LABELS = {
    'versionadded': 'New in the ',
    'versionchanged': 'Changed in the ',
    'versionremoved': 'Removed from the ',
    'deprecated': 'Deprecated in the ',
}


def _base_version(tag):
    """Numerical part of a version, without any suffix, e.g. "1.4.0" for "v1.4.0pre8" """
    match = re.match(r'v?(\d+(?:\.\d+)*)', tag)
    return match[1] if match else ''


def _version_tuple(tag):
    return tuple(int(i) for i in _base_version(tag).split('.') if i)


def fetch_releases(app, config):
    """Retrieve the latest release, and all pre-releases; any change triggers a rebuild of all pages"""
    request = urllib.request.Request(RELEASES_URL, headers={'Accept': 'application/vnd.github+json'})
    if token := config.sphinx_github_changelog_token:
        request.add_unredirected_header('Authorization', f'Bearer {token}')
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            releases = [r for r in json.load(response) if not r['draft']]
        config.cepgen_latest_release = max((r['tag_name'] for r in releases if not r['prerelease']),
                                           key=_version_tuple, default='')
        config.cepgen_prereleases = [r['tag_name'] for r in releases if r['prerelease']]
    except (OSError, ValueError, KeyError, TypeError) as err:
        logger.warning(f'Failed to retrieve the list of CepGen releases: {err}')


class DevelopmentVersionChange(VersionChange):
    def run(self):
        ret = super().run()
        latest = self.config.cepgen_latest_release
        if not latest or _version_tuple(self.arguments[0]) <= _version_tuple(latest):
            return ret
        for label in ret[0].findall(nodes.inline):
            if 'versionmodified' in label['classes']:
                ending = ': ' if label.astext().endswith(': ') else '.'
                label.children = []
                label += [nodes.Text(LABELS[self.name]), nodes.literal('', 'main'),
                          nodes.Text(' development branch, not yet released' + ending)]
                break
        return ret


class prereleases(nodes.General, nodes.Element):
    """Collapsed block of consecutive pre-releases of one version"""


def visit_prereleases(self, node):
    self.body.append(f'<details class="cg-prereleases"><summary>{self.encode(node["label"])}</summary>\n')


def depart_prereleases(self, node):
    self.body.append('</details>\n')


class CollapsedChangelogDirective(ChangelogDirective):
    def run(self):
        config = self.state.document.settings.env.config
        # sections identifiers, as built by sphinx_github_changelog
        versions = {nodes.make_id('release-' + tag.removeprefix('v')): _base_version(tag)
                    for tag in config.cepgen_prereleases}
        ret = []
        for version, sections in itertools.groupby(
                super().run(), key=lambda node: versions.get((node.get('ids') or [''])[0])):
            sections = list(sections)
            if version is None:
                ret += sections
            else:
                ret.append(prereleases('', *sections, label=f'Pre-releases of version {version} ({len(sections)})'))
        return ret


def setup(app):
    app.setup_extension('sphinx_github_changelog')
    app.add_config_value('cepgen_latest_release', '', 'env')
    app.add_config_value('cepgen_prereleases', [], 'env')
    app.connect('config-inited', fetch_releases)
    for name in LABELS:
        app.add_directive(name, DevelopmentVersionChange, override=True)
    app.add_node(prereleases, html=(visit_prereleases, depart_prereleases),
                 **{builder: (lambda self, node: None, lambda self, node: None)
                    for builder in ('latex', 'text', 'man', 'texinfo')})
    app.add_directive('changelog', CollapsedChangelogDirective, override=True)
    return {'version': '1.0', 'parallel_read_safe': True, 'parallel_write_safe': True}
