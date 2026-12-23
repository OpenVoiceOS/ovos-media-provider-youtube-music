"""Artists, albums and the service name, against recorded YouTube Music answers."""
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from mediavocab import MediaType, Signals

from ovos_media_provider_youtube_music import YouTubeMusicMediaProvider

RECORDED = json.loads(Path(__file__).with_name("recorded.json").read_text(encoding="utf-8"))


class RecordedClient:
    """Answers like ``ytmusicapi.YTMusic``."""

    def search(self, query, filter=None):
        return [dict(r) for r in RECORDED["search"][f"{query}|{filter}"]]

    def get_artist(self, browse_id):
        return RECORDED["get_artist"][browse_id]

    def get_album(self, browse_id):
        return RECORDED["get_album"][browse_id]

    def get_playlist(self, browse_id):
        return RECORDED["get_playlist"][browse_id]


def ask(title, lang="en-US", medium=MediaType.MUSIC):
    with patch("tutubo.ytmus._get_ytmus", return_value=RecordedClient()):
        return YouTubeMusicMediaProvider().search(Signals(title=title, medium=medium), lang=lang)


def best(releases):
    """The choice of the pipeline: the best score, then the first."""
    return max(releases, key=lambda r: r.match_confidence)


def credit(release):
    return release.work.credits[0].entity.name


def test_an_artist_gets_a_track_of_the_artist():
    top = best(ask("zz top"))
    assert "ZZ Top" in credit(top)
    assert top.match_confidence >= 0.9
    assert top.uri.startswith("https://music.youtube.com/watch?v=")


def test_an_album_gets_a_track_of_the_album():
    top = best(ask("the dark side of the moon"))
    assert "Pink Floyd" in credit(top)  # an artist and other songs have the same name
    assert top.match_confidence >= 0.8


def test_a_song_with_its_artist():
    top = best(ask("bohemian rhapsody by queen"))
    assert top.work.title.startswith("Bohemian Rhapsody")
    assert "Queen" in credit(top)
    assert top.match_confidence >= 0.8


@pytest.mark.parametrize("lang,title", [
    ("en-US", "frank sinatra on youtube music"), ("en-US", "youtube music frank sinatra on"),
    ("pt-PT", "frank sinatra on youtube music"), ("fr-FR", "frank sinatra on youtube musique"),
])
def test_the_service_name_is_not_searched(lang, title):
    top = best(ask(title, lang))
    assert "Frank Sinatra" in credit(top)
    assert top.match_confidence >= 0.8


def test_the_service_alone_searches_nothing():
    assert ask("youtube music") == []


def test_only_music_requests():
    assert ask("zz top", medium=MediaType.RADIO) == []
    assert ask("zz top", medium=MediaType.GENERIC)


def test_a_cover_has_800_pixels():
    song = {"resultType": "song", "title": "Tush", "videoId": "x", "artists": [{"name": "ZZ Top"}]}
    for url, large in [
        ("https://yt3.googleusercontent.com/abc=w120-h120-l90-rj",
         "https://yt3.googleusercontent.com/abc=w800-h800-l90-rj"),
        # these addresses are signed for one size
        ("https://i.ytimg.com/vi/x/hqdefault.jpg?sqp=a&rs=b",) * 2,
    ]:
        found = [{**song, "thumbnails": [{"url": url}]}]
        with patch("tutubo.ytmus._get_ytmus") as client:
            client.return_value.search.side_effect = \
                lambda query, filter=None: found if filter == "songs" else []
            releases = YouTubeMusicMediaProvider().search(Signals(title="tush"), lang="en-US")
        assert [r.image for r in releases] == [large]
