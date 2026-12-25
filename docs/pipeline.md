# OCP pipeline
<!-- agent-hint
covers: how the OCP pipeline loads the provider, which requests reach it, its configuration and playback
source: ovos_media_provider_youtube_music/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: search.md, python.md
-->

This page tells how the OCP pipeline uses the provider, and how a result plays.

## Loading

The provider is a plugin of this entry point:

| Entry point group | Name | Class |
|---|---|---|
| `opm.media.provider` | `youtube_music` | `ovos_media_provider_youtube_music:YouTubeMusicMediaProvider` |

[ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin)
loads media providers from version 1.3.0a1. Its stable release 1.1.18 does not load
them. The pipeline loads each installed provider when it starts.

The settings of the provider are in this block of `mycroft.conf`:
`intents.ovos-ocp-pipeline-plugin.media_providers.youtube_music`. When the pipeline
block has no `media_providers` key, the pipeline reads the top-level `media_providers`
block.

| You want to | Set |
|---|---|
| Turn off this provider | `"enabled": false` in the `youtube_music` block |
| Turn off all media providers | `"enabled": false` in the `media_providers` block |

## Requests that reach the provider

The provider declares these media types of
[mediavocab](https://github.com/TigreGotico/mediavocab):

| Media type |
|---|
| `MUSIC` |
| `MUSIC_VIDEO` |

The pipeline asks the provider about music requests and about requests with no media
type. When another installed provider or skill serves radio, podcasts or movies, the
pipeline does not ask this provider about those requests.

When no installed provider or skill serves the type, the pipeline handles a play request
that has a name, such as the name of a station, as a request with no media type. It then
asks this provider.

A request that names only a media type, such as "play some music", has no title. The
provider returns no result for it.

## Ranking

The pipeline keeps the first 50 results of each provider, in the order that the provider
returns them. It multiplies `match_confidence` by 100. Then it removes each result below
its `min_score`, 50 by default.

The pipeline stops the wait for a provider after `max_timeout` seconds, 15 by default.

## Playback

A result holds the address of a page on `music.youtube.com` or `www.youtube.com`. It
does not hold the address of an audio stream. The player must get the stream from the
page.

OpenVoiceOS players use stream extractor plugins (`opm.ocp.extractor`) for this.
Without one, the media backend gets the page address.

[ovos-ocp-youtube-plugin](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin) is an
extractor for YouTube addresses.

Its releases from 0.0.3 require `tutubo` below 3.0.0.
This package requires `tutubo` 4.3.1a1 or higher. Thus these releases do not install
in the same Python environment as this package. The pull request
[ovos-ocp-youtube-plugin#23](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/pull/23) changes this requirement.

A result with the YouTube Music video type `OMV` or `UGC` has the media type
`MUSIC_VIDEO`. The pipeline gives such a result the video playback type.

---

[← Prev](search.md) · [Home](index.md) · [Next →](python.md)
