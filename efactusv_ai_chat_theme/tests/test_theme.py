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
BUNDLES = ('web.assets_web', 'web.assets_web_dark')

# Classes of the chat and of the menus and the dialog it opens elsewhere in the page.
ROOTS = (
    'mk_chat',
    'mk_window',
    'mk_systray_menu',
    'mk_agent_menu',
    'mk_pill_menu',
    'mk_tools_menu',
    'mk_share_dialog',
    'ef_header_menu',
)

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
        cls.bundles = {
            name: cls.env['ir.qweb']._get_asset_bundle(name, js=False) for name in BUNDLES
        }
        cls.css = {name: bundle.preprocess_css() for name, bundle in cls.bundles.items()}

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

    def _selectors(self, css: str) -> list[str]:
        """Return the selectors of a compiled stylesheet, minus their arguments."""
        css = re.sub(r'/\*.*?\*/|"[^"]*"|\'[^\']*\'', '', css, flags=re.DOTALL)
        found = True
        while found:
            css, found = re.subn(r'\([^()]*\)', '', css)
        css = re.sub(r'@keyframes ef-[\w-]+\s*\{(?:[^{}]*\{[^{}]*\})*\s*\}', '', css)
        css = re.sub(r'@(?:media|container)\b[^{]*\{', '', css)
        css = re.sub(r'\[[^\]]*\]', '', css)
        groups = re.findall(r'([^{};]+)\{', css)
        return [selector.strip() for group in groups for selector in group.split(',')]

    def _outside(self, css: str) -> list[str]:
        """Return the selectors that may match something outside the chat.

        A selector stays inside when its first element is a root and the rest hangs
        from it: a sibling of the root is another part of the page.
        """
        root = rf'[\w.-]*\.(?:{"|".join(ROOTS)})(?![\w-])[^\s>+~]*'
        inside = re.compile(rf'{root}(?![^\s>+~])(?!\s*[+~])')
        return [item for item in self._selectors(css) if not inside.match(item)]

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
                    self.assertGreaterEqual(contrast(ink, paper), minimum)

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

    def test_compiled_selectors_stay_inside_the_chat(self):
        for name, bundle in self.bundles.items():
            for sheet in bundle.stylesheets:
                if f'/{MODULE}/' not in (sheet.url or ''):
                    continue
                with self.subTest(bundle=name, file=sheet.url):
                    self.assertTrue(self._selectors(sheet.content))
                    self.assertFalse(self._outside(sheet.content))

    def test_a_selector_that_leaves_the_chat_is_caught(self):
        outside = (
            'button',
            '.o_list_view .mk_chat button',
            '.mk_chatter button',
            '.mk_chat + .o_list_view button',
            '.mk_chat ~ .o_form_view input',
            '.mk_chat.mk_chat.show+.o_list_view',
            '.mk_window:not(.mk_chat .btn) ~ .o_form_view',
            '.mk_chat[class*="mk_"] + .o_list_view',
            '.mk_chat .btn, .mk_chat ~ .btn',
        )
        inside = (
            '.mk_chat',
            '.mk_chat.mk_chat.mk_window .mk_tool',
            '.mk_chat > .mk_tool + .mk_tool',
            '.mk_chat .mk_tool:has(~ .mk_tool) ~ .mk_tool:hover',
            '.mk_pill_menu .dropdown-item, .mk_window>button',
        )
        for selector in outside:
            with self.subTest(selector=selector):
                self.assertTrue(self._outside(f'{selector} {{}}'))
        for selector in inside:
            with self.subTest(selector=selector):
                self.assertFalse(self._outside(f'{selector} {{}}'))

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
        for name, bundle in self.bundles.items():
            with self.subTest(bundle=name):
                self.assertFalse(bundle.css_errors)
                self.assertIn('--ef-hit', self.css[name])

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
