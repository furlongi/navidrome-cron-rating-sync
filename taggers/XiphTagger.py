import mutagen

from .tagger import Tagger


class XiphTagger(Tagger):
    # Xiph   (flac, ogg, opus)
    name = "Xiph"

    def read(self, audio):
        tags = audio.tags
        if tags is None:
            return None

        for key, val in tags.items():
            if key.lower() == Tagger.FMPS_KEY.lower():
                if isinstance(val, list):
                    return str(val[0]) if val else None

                return str(val)
        return None

    def write(self, audio, value):
        tags = self._tags(audio)
        for key in [k for k in tags.keys() if k.lower() == Tagger.FMPS_KEY.lower()]:
            del tags[key]

        tags[Tagger.FMPS_KEY] = value


if __name__ == "__main__":
    # python -m taggers.XiphTagger
    pass

    # tagger = XiphTagger()

    # path = ""

    # mfile = mutagen.File(path)
    # print(tagger.read(mfile))

    # tagger.write(mfile, "0.6")

    # mfile.save()
