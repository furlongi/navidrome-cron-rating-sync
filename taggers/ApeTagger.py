from mutagen import FileType
from mutagen.apev2 import APEv2
from mutagen.id3 import ID3, TXXX
from mutagen.mp4 import MP4FreeForm, MP4Tags

from .tagger import Tagger


class ApeTagger(Tagger):
    # APEv2  (wv, ape, mpc)
    name = "APEv2"

    def read(self, audio):
        tags = audio.tags
        if not isinstance(tags, APEv2):
            return None

        for key in tags.keys():
            if key.lower() == Tagger.FMPS_KEY.lower():
                return str(tags[key])

        return None

    def write(self, audio, value):
        tags = self._tags(audio)

        for key in [k for k in tags.keys() if k.lower() == Tagger.FMPS_KEY]:
            del tags[key]

        tags[Tagger.FMPS_KEY.lower()] = value
