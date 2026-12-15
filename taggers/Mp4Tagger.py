import mutagen
from mutagen.mp4 import MP4FreeForm

from .tagger import Tagger


class Mp4Tagger(Tagger):
    # MP4    (m4a, mp4, m4b)
    name = "MP4"
    KEYS = (
        "----:com.apple.iTunes:FMPS_Rating",
        "----:org.freedesktop.FMPS:FMPS_Rating",
    )

    def read(self, audio):
        tags = audio.tags
        if tags is None:
            return None

        for key in self.KEYS:
            val = tags.get(key)
            if val:
                return val[0].decode("utf-8", "replace")

        return None

    def write(self, audio, value):
        tags = self._tags(audio)
        for key in self.KEYS:
            tags[key] = [MP4FreeForm(value.encode("utf-8"))]


if __name__ == "__main__":
    # python -m taggers.Mp4Tagger
    pass

    # tagger = Mp4Tagger()

    # path = ""

    # mfile = mutagen.File(path)
    # print(tagger.read(mfile))

    # tagger.write(mfile, "1.0")

    # mfile.save()
