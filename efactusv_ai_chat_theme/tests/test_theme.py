from __future__ import annotations

import re
from collections import Counter
from copy import deepcopy
from pathlib import Path

from lxml import etree

from odoo.tests import TransactionCase, tagged
from odoo.tools.misc import file_path
from odoo.tools.template_inheritance import apply_inheritance_specs

MODULE = 'efactusv_ai_chat_theme'

SURFACES = ('bg', 'bg-muted', 'bg-soft', 'bg-raised', 'hover', 'select', 'user')
CODE = ('text', 'comment', 'key', 'string', 'keyword', 'title', 'variable')

# Text needs 4.5:1 on every surface it is drawn on (WCAG 2.2, 1.4.3).
TEXT = {
    'text': (*SURFACES, 'live-bg', 'ok-bg', 'warn-bg', 'danger-bg'),
    'text-muted': SURFACES,
    'primary': SURFACES,
    'live': ('bg', 'bg-muted', 'bg-soft', 'hover', 'select', 'live-bg'),
    'ok': ('bg', 'bg-muted', 'bg-soft', 'ok-bg'),
    'warn': ('bg', 'bg-muted', 'bg-soft', 'hover', 'select', 'warn-bg'),
    'danger': ('bg', 'bg-muted', 'bg-soft', 'hover', 'danger-bg'),
    'mark-text': ('mark', 'mark-active'),
    **{f'code-{name}': ('code-bg', 'bg') for name in CODE},
}
# Control edges, focus rings and state dots need 3:1 (1.4.11 and 2.4.13).
GRAPHICS = {
    'control': ('bg', 'bg-muted'),
    'focus': ('bg', 'bg-muted', 'bg-raised', 'user', 'select'),
    'warn-mark': ('bg', 'bg-muted'),
}
FILLS = ('fill', 'fill-hover', 'fill-press', 'danger-fill')


def luminance(color: str) -> float:
    channels = (int(color[i : i + 2], 16) / 255 for i in (1, 3, 5))
    red, green, blue = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels
    )
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one: str, other: str) -> float:
    high, low = sorted((luminance(one), luminance(other)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@tagged('post_install', '-at_install')
class TestTheme(TransactionCase):
    """Check what a merge of muk_ai or a palette change could silently break."""

    # ----------------------------------------------------------
    # Setup
    # ----------------------------------------------------------

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        source = Path(file_path(f'{MODULE}/static/src'))
        cls.scss = {path.name: path.read_text() for path in source.rglob('*.scss')}
        cls.templates = sorted(source.rglob('*.xml'))

    # ----------------------------------------------------------
    # Helper
    # ----------------------------------------------------------

    def _palette(self, name: str) -> dict[str, str]:
        """Return the colours of one Sass map of ``tokens.scss``."""
        block = self.scss['tokens.scss'].split(f'$ef-chat-{name}: (')[1].split('\n);')[0]
        return dict(re.findall(r"'([\w-]+)': (#[0-9a-f]{6}),", block))

    def _paths(self, bundle: str) -> list[str]:
        """Return the files of the theme in a bundle, in load order."""
        paths = self.env['ir.asset']._get_asset_paths(bundle, {})
        return [path[0] for path in paths if f'/{MODULE}/' in path[0]]

    def _fingerprint(self, root: etree._Element) -> Counter:
        """Return every attribute and class of a template, with how often it appears."""
        found = Counter()
        for node in root.iter(etree.Element):
            found[node.tag] += 1
            for name, value in node.attrib.items():
                if name == 'class':
                    found.update((node.tag, 'class', item) for item in value.split())
                else:
                    found[node.tag, name, value] += 1
        return found

    # ----------------------------------------------------------
    # Tests
    # ----------------------------------------------------------

    def test_contrast(self):
        for theme in ('light', 'dark'):
            palette = self._palette(theme)
            pairs = [
                (4.5, palette[ink], palette[paper], f'{ink} / {paper}')
                for ink, papers in TEXT.items()
                for paper in papers
            ]
            pairs += [
                (3.0, palette[mark], palette[paper], f'{mark} / {paper}')
                for mark, papers in GRAPHICS.items()
                for paper in papers
            ]
            pairs += [(4.5, '#ffffff', palette[fill], f'white / {fill}') for fill in FILLS]
            for minimum, ink, paper, label in pairs:
                with self.subTest(theme=theme, pair=label):
                    self.assertGreaterEqual(round(contrast(ink, paper), 2), minimum)

    def test_agent_colors(self):
        block = self.scss['modules.scss'].split('$ef-chat-agents: (')[1].split(');')[0]
        colors = dict(re.findall(r'(\w+): (#[0-9a-f]{6}),', block))
        self.assertEqual(len(colors), 8)
        for name, color in colors.items():
            with self.subTest(color=name):
                self.assertGreaterEqual(contrast('#ffffff', color), 4.5)

    def test_theme_stays_inside_the_chat(self):
        for name, content in self.scss.items():
            code = re.sub(r'//[^\n]*|/\*.*?\*/', '', content, flags=re.DOTALL)
            with self.subTest(file=name):
                self.assertNotIn(':root', code)
                self.assertNotRegex(code, r'\$o-[\w-]+\s*:')
                self.assertNotRegex(code, r'@import|https?:|@font-face')

    def test_variables_are_defined_and_used(self):
        code = '\n'.join(self.scss.values())
        roles = re.search(r'@each \$role\s+in (.*?)\{', code, re.DOTALL)[1]
        defined = set(re.findall(r'(--ef-[\w-]+):', code))
        defined |= {f'--ef-{role}' for role in re.findall(r"'([\w-]+)'", roles)}
        used = set(re.findall(r'var\((--ef-[\w-]+)', code))
        self.assertFalse(used - defined, 'used but never defined')
        self.assertFalse(defined - used, 'defined but never used')

    def test_dark_styles_load_last_and_only_in_the_dark_bundle(self):
        dark = f'/{MODULE}/static/src/scss/theme.dark.scss'
        self.assertNotIn(dark, self._paths('web.assets_backend'))
        self.assertNotIn(dark, self._paths('web.assets_web'))
        self.assertEqual(self._paths('web.assets_web_dark')[-1], dark)

    def test_every_source_file_is_loaded(self):
        loaded = {Path(path).name for path in self._paths('web.assets_web_dark')}
        self.assertFalse(set(self.scss) - loaded)
        self.assertFalse({path.name for path in self.templates} - loaded)

    def test_bundles_compile(self):
        for name in ('web.assets_web', 'web.assets_web_dark'):
            with self.subTest(bundle=name):
                bundle = self.env['ir.qweb']._get_asset_bundle(name, js=False)
                css = bundle.preprocess_css()
                self.assertFalse(bundle.css_errors)
                self.assertIn('--ef-hit', css)

    def test_templates_keep_everything_of_the_original(self):
        root = Path(file_path('muk_ai/static/src'))
        originals = {
            template.get('t-name'): template
            for path in root.rglob('*.xml')
            for template in etree.parse(path).getroot().iterchildren(etree.Element)
        }
        for path in self.templates:
            for extension in etree.parse(path).getroot().iterchildren(etree.Element):
                name = extension.get('t-inherit')
                with self.subTest(file=path.name, template=name):
                    self.assertEqual(extension.get('t-inherit-mode'), 'extension')
                    before = self._fingerprint(originals[name])
                    originals[name] = apply_inheritance_specs(
                        deepcopy(originals[name]), list(extension)
                    )
                    self.assertFalse(before - self._fingerprint(originals[name]))
