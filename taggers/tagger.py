import mutagen


class Tagger:
    name = "base"
    FMPS_KEY: str = "FMPS_Rating"

    @staticmethod
    def _tags(audio: mutagen.FileType):
        if audio.tags is None:
            audio.add_tags()  # raises MutagenError if impossible
        return audio.tags

    def read(self, audio: mutagen.FileType) -> str | None:
        raise NotImplementedError

    def write(self, audio: mutagen.FileType, value: str) -> None:
        raise NotImplementedError
