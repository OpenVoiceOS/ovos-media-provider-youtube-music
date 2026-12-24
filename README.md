# ovos-media-provider-youtube-music
<!-- agent-hint
covers: what the plugin does, its install, its configuration and one Python example
source: ovos_media_provider_youtube_music/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) media provider plugin searches
YouTube Music. The OCP pipeline loads it, asks it for music and plays a result. It
replaces the OCP search skill
[ovos-skill-youtube-music](https://github.com/OpenVoiceOS/ovos-skill-youtube-music).

The plugin needs an internet connection. It needs no account and no API key.

A search returns songs. It also returns the tracks of the first artist, album or
playlist, when the name matches the request well enough. The provider removes the name
of the service from the request: `frank sinatra on youtube music` searches
`frank sinatra on`.

## Install

```bash
uv pip install --prerelease=allow ovos-media-provider-youtube-music "ovos-ocp-pipeline-plugin>=1.3.0a1"
```

`--prerelease=allow` is necessary: this package has only prereleases, and it needs a
prerelease of `ovos-plugin-manager`. Run the command in the Python environment that runs
OpenVoiceOS. Then restart OpenVoiceOS.

A result is the address of a YouTube Music or YouTube page, not an audio stream. Read
[Playback](docs/pipeline.md#playback) before you use the plugin.

## Configuration

The plugin works with no configuration. To change a setting, edit `mycroft.conf`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "youtube_music": {
          "max_results": 10
        }
      }
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `max_results` | `10` | The largest number of songs from the song search. It is also the largest number of tracks from one artist, album or playlist. |

Give `max_results` a value of 1 or more. The provider does not check the value. Set
`"enabled": false` in the same block to turn off the provider.

## Example

```python
from mediavocab import MediaType, Signals

from ovos_media_provider_youtube_music import YouTubeMusicMediaProvider

provider = YouTubeMusicMediaProvider({"max_results": 3})
signals = Signals(title="zz top", medium=MediaType.MUSIC)
for release in provider.search(signals, lang="en-US"):
    print(release.match_confidence, release.work.title, release.uri)
```

The output depends on the YouTube Music catalogue.

## Documentation

| Page | What you get there |
|---|---|
| [Search](docs/search.md) | What one request searches, the score and the service name words. |
| [OCP pipeline](docs/pipeline.md) | Which requests reach the provider, its configuration and playback. |
| [Python](docs/python.md) | The class, the arguments of `search()` and the fields of a result. |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ovos-media/) | The media service and the media provider plugins that replace OCP skills. |

## License

Apache-2.0. See [LICENSE](LICENSE).
