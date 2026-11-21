"""Test covicovey configuration and content."""

from pathlib import Path
from tomllib import loads

from html5lib import parse
from markdown import markdown
from zensical.config import parse_config

thanksgiving_post = Path('docs/2023/11/23/thanksgiving-songs.md')


def test_zensical_covey_path() -> None:
    project = loads(Path('zensical.toml').read_text())['project']
    assert project['site_url'] == 'https://cov.ing/covey/'
    assert project['site_dir'] == 'site/covey'


def test_thanksgiving_post_links() -> None:
    post = thanksgiving_post.read_text()
    assert 'openhymnal.org/Lyrics/For_The_Beauty_Of_The_Earth-Dix.html' in post
    assert 'openhymnal.org/Lyrics/We_Gather_Together-Kremser.html' in post
    assert 'musescore.com/user/1089156/scores/5849416' in post


def test_unicode_music_fence() -> None:
    config = parse_config('zensical.toml')
    html = markdown(
        thanksgiving_post.read_text(),
        extensions=config['markdown_extensions'],
        extension_configs=config['mdx_configs'],
    )
    score = parse(html, namespaceHTMLElements=False).find('.//figure[@class="unicoda"]')
    assert score is not None
    assert len(score.findall('./div[@class="measure"]')) == 12
    staff = score.findall('./div[@class="measure"]/div/span')
    positions = [span.attrib['data-pos'] for span in staff]
    assert [position for position in positions if '-' in position] == ['G-2', 'c-1', 'a-1']
    assert sum('-' not in position for position in positions) == 44
    assert any(span.text == '\U0001d15f' for span in staff)  # MUSICAL SYMBOL QUARTER NOTE
    rows = score.findall('./div[@class="measure"]/p')
    assert len(rows) == 12
    assert sum(map(len, rows)) == 44
    lyrics = [[(span.text or '').strip() for span in row] for row in rows]
    assert lyrics[0][3] == 'beau-'
    assert lyrics[3][-1] == 'skies,'
    assert lyrics[5][-1] == 'birth'
    assert lyrics[9][-1] == 'raise,'
    assert lyrics[11][-1] == 'praise.'
    assert all(span.attrib['data-pos'].startswith('A') for row in rows for span in row)
    assert 'https://raw.githubusercontent.com/google/fonts/main/ofl/notomusic/' in html
