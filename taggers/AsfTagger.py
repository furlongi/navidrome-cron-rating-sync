from mutagen import FileType
from mutagen.apev2 import APEv2
from mutagen.id3 import ID3, TXXX
from mutagen.mp4 import MP4FreeForm, MP4Tags

from .tagger import Tagger


class AsfTagger(Tagger):
    # ASF    (wma, asf)
    name = "ASF"

    def read(self, audio):
        tags = audio.tags
        if tags is None:
            return None

        for key, val in tags.items():
            if key.lower() == Tagger.FMPS_KEY.lower():
                return str(val)

        return None

    def write(self, audio, value):
        tags = self._tags(audio)
        tags[Tagger.FMPS_KEY.lower()] = value
