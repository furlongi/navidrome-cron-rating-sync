import mutagen
from mutagen.id3 import ID3, TXXX

from .tagger import Tagger


class Id3Tagger(Tagger):
    # ID3v2  (mp3, wav, aiff, dsf)
    name = "ID3v2"

    @staticmethod
    def _matches(tags: ID3):
        for tag in tags.getall("TXXX"):
            if tag is None or tag.desc is None:
                continue

            if tag.desc.lower() == Tagger.FMPS_KEY.lower():
                yield tag

    def read(self, audio):
        tags = audio.tags
        if not isinstance(tags, ID3):
            return None

        for tag in self._matches(tags):
            return str(tag.text[0]) if tag.text else None

        return None

    def write(self, audio, value):
        tags = self._tags(audio)
        for tag in list(self._matches(tags)):
            del tags[tag.HashKey]

        tags.add(TXXX(encoding=3, desc=Tagger.FMPS_KEY, text=value))


if __name__ == "__main__":
    # python -m taggers.Id3Tagger
    pass

    # tagger = Id3Tagger()

    # path = ""

    # mfile = mutagen.File(path)
    # print(tagger.read(mfile))

    # tagger.write(mfile, "0.4")

    # mfile.save()
