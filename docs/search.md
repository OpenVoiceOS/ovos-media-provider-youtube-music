# Search
<!-- agent-hint
covers: the YouTube Music searches of one request, the score, the order and the service name words
source: ovos_media_provider_youtube_music/__init__.py, ovos_media_provider_youtube_music/locale/
generated: no
verify: python3 docs/check_examples.py
see: pipeline.md, python.md
-->

This page tells what the provider searches for one request. It also tells how each result gets a score.

## The text of the search

The provider reads the title of the request. It removes the name of the service from
the title. It removes whole words only, and it ignores case. Then it searches the
remaining text.

For example, `frank sinatra on youtube music` searches `frank sinatra on`.

When no text remains, the provider returns no result. Thus the title `youtube music`
gives nothing.

The words of the name come from two files in `locale/`. The provider removes the words
of `youtube_music_skill.voc` first, then the words of `youtube.voc`. A line such as
`(youtube|you tube) music` matches `youtube music` and `you tube music`.

A language without a file uses the file of a close language, or the `en-US` file. The
`ovos-spec-tools` library decides which languages are close.

| Language | `youtube_music_skill.voc` | `youtube.voc` |
|---|---|---|
| pt-PT | en-US words | en-US words |
| pt-BR | en-US words | en-US words |
| es-CO | en-US words | en-US words |
| fr-FR | `(youtube\|you tube) music`, `(youtube\|you tube) musique`, `musique youtube` | `youtube`, `you tube` |
| it-IT | `(youtube\|you tube) music (skill\|)`, `(skill\|skill di) (youtube\|you tube) music` | `(youtube\|you tube)` |
| de-DE | en-US words | `youtube`, `you tube` |
| nl-NL | en-US words | en-US words |
| da-DK | en-US words | en-US words |
| kab | en-US words | en-US words |
| hi-IN | en-US words | en-US words |
| bn-IN | en-US words | en-US words |
| mwr | en-US words | en-US words |
| en-US | `(youtube\|you tube) music`, `(youtube\|you tube) music skill` | `youtube`, `you tube` |

The language changes only these words. The provider sends no language to YouTube Music.

## The searches

The provider uses the `YoutubeMusicSearch` class of
[tutubo](https://github.com/LeMetadatarr/tutubo). It runs five searches at the same time:

| Search | Items read | What the provider returns |
|---|---|---|
| `iterate_all` | `1` | The top result of the service: a song, a video, or the tracks of a collection. |
| `iterate_tracks` | `max_results` | Songs. |
| `iterate_artists` | `1` | Tracks of the first artist. |
| `iterate_albums` | `1` | Tracks of the first album. |
| `iterate_playlists` | `1` | Tracks of the first playlist. |

A collection is an artist, an album or a playlist. It has no stream of its own, so the
provider returns its tracks. It takes `max_results` tracks or fewer from one collection.

## The score

Each result has a `match_confidence` from 0.0 to 1.0. The score compares the text of
the search with a name, and it ignores case. It is the larger of these two values:

- the similarity of the text and the title, multiplied by the title weight
- the similarity of the text and "title artist", with the words in any order

The second value exists only when the result has an artist.

A song or a video gets its own score, and no score is too low for it. A collection adds
its tracks only when its score reaches `NAMED_COLLECTION`. Each of these tracks gets the
score of the collection.

| Constant | Value | Effect |
|---|---|---|
| title weight | `0.9` | A match of the title alone gives this score at most. |
| `NAMED_COLLECTION` | `0.72` | The lowest score at which a collection adds its tracks. |

## The order

The results keep the order of the table of searches. Thus the top result of the service
comes first. The OCP pipeline plays the first of the results that have the highest score.

One search gives at most five times `max_results` results. The provider does not remove
duplicates, so one track can occur two or more times.

## Failures

When one of the five searches fails, the provider writes the error to the log. It
returns the results of the other searches.

When the request for the tracks of a collection fails, that collection adds no results.
`tutubo` hides most of these errors, so the log can have no line for them.

When the provider cannot convert one track, it writes the error to the log and omits
that track.

---

[Home](index.md) · [Next →](pipeline.md)
