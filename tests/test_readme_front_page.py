"""The README opens with one logo that reads the same on a light and on a dark page."""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / 'README.md'
IMAGES = ROOT / '.github' / 'images'
LOGO = IMAGES / 'banner.svg'
LOGO_ADDRESS = '.github/images/banner.svg'
LOGO_ALT = 'Claude Code Artifacts'
LOGO_BLOCK = f'<h1 align="center">\n  <img alt="{LOGO_ALT}" src="{LOGO_ADDRESS}" width="600">\n</h1>\n'
IMAGE_ADDRESS = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"')
# What makes a page choose between images by a color scheme.
SCHEME_SWITCHES = ('<picture', '<source', 'prefers-color-scheme', '#gh-light-mode-only', '#gh-dark-mode-only')
SVG = '{http://www.w3.org/2000/svg}'
# The white of the plate behind the logo, on which every color of the logo reads on every page.
PLATE_FILL = '#FFFFFF'
# The contrast ratio WCAG 2 asks of large text against its background; the lettering is drawn far larger than that.
LARGE_TEXT_CONTRAST = 3.0


def painted(root: ET.Element) -> list[ET.Element]:
    """Return the elements of an image that carry a fill, in the order they are painted.

    Returns:
        Every element with a `fill` attribute, in document order.
    """
    return [element for element in root.iter() if element.get('fill') is not None]


def luminance(color: str) -> float:
    """Return the relative luminance of a `#RRGGBB` color, as WCAG 2 defines it.

    Returns:
        A number from 0 for black to 1 for white.
    """
    channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    red, green, blue = (channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in channels)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def test_readme_opens_with_the_logo_block() -> None:
    page = README.read_text(encoding='utf-8')

    assert page.startswith(LOGO_BLOCK + '\n')


def test_readme_shows_one_logo_file_whatever_the_color_scheme() -> None:
    """The page theme can differ from the browser's color scheme, so an image chosen by either can be the wrong one."""
    page = README.read_text(encoding='utf-8')

    assert IMAGE_ADDRESS.findall(page) == [LOGO_ADDRESS]
    for switch in SCHEME_SWITCHES:
        assert switch not in page, switch


def test_readme_shows_every_file_of_the_images_directory() -> None:
    page = README.read_text(encoding='utf-8')
    names = sorted(path.name for path in IMAGES.iterdir())

    assert names
    for name in names:
        assert f'.github/images/{name}' in page, name


def test_readme_has_no_deepwiki_link() -> None:
    assert 'deepwiki' not in README.read_text(encoding='utf-8').lower()


def test_logo_paints_an_opaque_white_plate_of_its_own_before_anything_else() -> None:
    """The plate is the background of everything the logo draws, so the logo looks the same on a light and on a dark page."""
    data = LOGO.read_bytes()
    root = ET.fromstring(data)
    _, _, width, height = root.get('viewBox', '').split()

    plate = painted(root)[0]

    assert root.tag == f'{SVG}svg'
    assert plate.tag == f'{SVG}rect'
    assert plate in list(root)
    assert (plate.get('x'), plate.get('y'), plate.get('width'), plate.get('height')) == ('0', '0', width, height)
    assert plate.get('fill', '').upper() == PLATE_FILL
    assert not {'opacity', 'fill-opacity', 'transform', 'style'} & set(plate.keys())
    assert all(element.tag != f'{SVG}style' for element in root.iter())
    assert b'prefers-color-scheme' not in data
    assert b'\r' not in data


def test_logo_names_the_product_as_the_readme_does() -> None:
    root = ET.fromstring(LOGO.read_bytes())

    title = root.find(f'{SVG}title')

    assert title is not None
    assert title.text == LOGO_ALT


def test_every_color_of_the_logo_reads_on_its_plate() -> None:
    plate, *others = painted(ET.fromstring(LOGO.read_bytes()))

    assert others
    for element in others:
        darker, lighter = sorted(luminance(part.get('fill', '')) for part in (plate, element))
        assert (lighter + 0.05) / (darker + 0.05) >= LARGE_TEXT_CONTRAST, element.get('fill')
