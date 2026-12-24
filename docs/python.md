# Python
<!-- agent-hint
covers: the class YouTubeMusicMediaProvider, the arguments of search() and the fields of a result
source: ovos_media_provider_youtube_music/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: search.md, pipeline.md
-->

This page is for a program that calls the provider without the OCP pipeline. The
[README](../README.md#example) has an example.

## The class

`ovos_media_provider_youtube_music.YouTubeMusicMediaProvider(config=None)` implements the
`MediaProvider` class of `ovos-plugin-manager`. `config` is a dictionary with the keys
of the [configuration](../README.md#configuration).

`search()` returns a list of `mediavocab.Release` objects. Its arguments are:

| Argument | Default | The provider reads it |
|---|---|---|
| `signals` | required | yes |
| `lang` | `"en-us"` | yes |
| `supported_playback_types` | `None` | no |
| `blocked_genres` | `None` | no |
| `region` | `None` | no |
| `session_id` | `None` | no |

From `signals`, the provider reads only `title` and `medium`. It returns an empty list
when `medium` is a type other than `MUSIC`, `MUSIC_VIDEO` or `GENERIC`. A `signals`
object with no `medium` is accepted.

The provider does not apply a content filter. YouTube Music marks some songs as
explicit. Those results have `explicit` in `work.content_genres`.

## Fields of a result

The `mediavocab_bridge` module of `tutubo` makes each result. The provider then sets
`match_confidence` and `image`.

| Field | Content |
|---|---|
| `work.title` | The title of the track. |
| `work.credits` | The artist, when YouTube Music gives one. |
| `work.media_type` | `MUSIC`, or `MUSIC_VIDEO` for a music video. |
| `work.runtime` | The length in seconds, when it is known. |
| `uri` | The address of the page of the track. |
| `image` | The cover address. A `googleusercontent.com` cover is set to 800 by 800 pixels. |
| `platform` | `youtube_music` |
| `match_confidence` | The [score](search.md#the-score). |

## Use outside OpenVoiceOS

The score uses `ovos_utils.parse.fuzzy_match`. It needs the `rapidfuzz` library to
compare the words in any order.

`ovos-workshop` installs `rapidfuzz` in an OpenVoiceOS system. This package does not.
Without it, `ovos-utils` writes an error to the log and compares the text in its own
order. Install `rapidfuzz` to prevent this.

---

[← Prev](pipeline.md) · [Home](index.md)
