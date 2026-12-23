"""OVOS MediaProvider plugin for YouTube Music.

Replaces the deprecated OCP search skill ``ovos-skill-youtube-music``. Instead of
answering ``ovos.common_play.query`` over the bus, this provider is loaded
in-process by the OCP pipeline, gated by the three-axis routing test, and its
:meth:`search` is called directly.

All YouTube Music access is delegated to the ``tutubo`` client library. Its
``YoutubeMusicSearch`` (backed by ``tutubo.ytmus`` / ``ytmusicapi``) yields
``MusicTrack`` wrappers, which this provider maps into ``mediavocab.Release``
objects via tutubo's ``mediavocab_bridge`` (``music_track_to_work`` /
``music_track_to_release``).

An artist, an album and a playlist have no stream of their own, so a request that
names one gets a ``Release`` for each of its tracks.
"""
import re
from concurrent.futures import ThreadPoolExecutor
from os.path import dirname, join
from typing import ClassVar, List, Optional, Set

from ovos_spec_tools.resources import LocaleResources
from ovos_utils.log import LOG
from ovos_utils.parse import MatchStrategy, fuzzy_match

from mediavocab import MediaType, Release, Signals
from ovos_plugin_manager.templates.media_provider import MediaProvider

from ovos_media_provider_youtube_music.version import __version__  # noqa: F401


# how well the name of an artist, album or playlist must match the request
NAMED_COLLECTION = 0.72


def _confidence(query: str, title: str, artist: str = "") -> float:
    """How well ``query`` matches a title, with or without the artist, 0.0-1.0.

    A title alone gets 0.9 at most: many songs have the name of something else.
    """
    query, title, artist = query.lower(), (title or "").lower(), (artist or "").lower()
    score = 0.9 * fuzzy_match(query, title)
    if artist:
        score = max(score, fuzzy_match(query, f"{title} {artist}",
                                       strategy=MatchStrategy.TOKEN_SORT_RATIO))
    return score


def _large_image(url: str) -> str:
    """A cover of 800 pixels instead of 120: Google serves the size that the url names."""
    if "googleusercontent.com/" not in url:
        return url
    return re.sub(r"=w\d+-h\d+", "=w800-h800", url)


class YouTubeMusicMediaProvider(MediaProvider):
    """Search YouTube Music and return ``mediavocab.Release`` playables."""

    name: ClassVar[str] = "youtube_music"

    # the pipeline ranks a provider that declares no type last
    SERVED_MEDIA: ClassVar[Set[MediaType]] = {MediaType.MUSIC, MediaType.MUSIC_VIDEO}

    def __init__(self, config: Optional[dict] = None):
        super().__init__(config)
        # max results per search, overridable via plugin config
        self.max_results: int = int(self.config.get("max_results", 10))
        self._locale = LocaleResources(join(dirname(__file__), "locale"))

    def _without_service(self, title: str, lang: str) -> str:
        """``title`` without the name of the service: "queen on youtube music" -> "queen on"."""
        for voc in ("youtube_music_skill", "youtube"):
            # a language without the file uses the English one: it is a brand name
            voc_lang = lang if self._locale.voc_list(voc, lang) else "en-US"
            title = self._locale.remove_voc(title, voc, voc_lang)
        return " ".join(title.split())

    def search(self, signals: Signals, lang: str = "en-us", *,
               supported_playback_types: Optional[Set[str]] = None,
               blocked_genres: Optional[Set[str]] = None,
               region: Optional[str] = None,
               session_id: Optional[str] = None) -> List[Release]:
        """Search YouTube Music for ``signals.title`` and return Releases.

        The songs, and the tracks of the first artist, album and playlist when
        the request names it. ``match_confidence`` says how well the request
        matches the name of the song, or of the artist, album or playlist. On a
        tie the first result plays, so the top result of the service comes first.
        """
        if signals.medium not in (None, MediaType.GENERIC, *self.SERVED_MEDIA):
            return []
        query = self._without_service(signals.title or "", lang)
        if not query:
            return []

        from tutubo import YoutubeMusicSearch
        from tutubo.ytmus import MusicTrack
        from tutubo.mediavocab_bridge import (
            music_track_to_work,
            music_track_to_release,
        )

        search = YoutubeMusicSearch(query)

        def tracks_of(iterate, limit):
            """The songs, or the tracks of an artist, album or playlist, each with a score."""
            found = []
            for item in iterate(max_res=limit):
                score = _confidence(query, item.title, item.artist)
                if isinstance(item, MusicTrack):
                    found.append((item, score))
                elif score >= NAMED_COLLECTION:
                    found += [(track, score) for track in item.tracks[:self.max_results]]
            return found

        kinds = [(search.iterate_all, 1), (search.iterate_tracks, self.max_results),
                 (search.iterate_artists, 1), (search.iterate_albums, 1),
                 (search.iterate_playlists, 1)]
        releases: List[Release] = []
        with ThreadPoolExecutor(max_workers=len(kinds)) as pool:
            for future in [pool.submit(tracks_of, *kind) for kind in kinds]:
                try:
                    tracks = future.result()
                except Exception:
                    LOG.exception(f"YouTube Music search failed for query: {query!r}")
                    continue
                for track, score in tracks:
                    try:
                        release = music_track_to_release(track, music_track_to_work(track))
                        release.match_confidence = score
                        release.image = _large_image(release.image)
                        releases.append(release)
                    except Exception:
                        LOG.exception("Failed to convert YouTube Music result to Release")
        return releases
