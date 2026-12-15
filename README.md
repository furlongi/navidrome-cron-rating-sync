# navidrome-cron-rating-sync

Script for myself to run a cron job against.

This reads the ratings in Navidrome and writes them into the song files with the `FMPS_Rating`
tag. That way it becomes more permanent instead of living in Navidrome db.


Only tested for:
- `mp3`
- `opus`
- `flac`
- `m4a`

Id3, MP4, and Xiph type files should all work based on tests. Anything else is untested and I just let
an AI write the template for them for completion, but I don't use those files.


Feel free to use or copy code.


## Usage
Only really needs to run


```
python main.py -d --dry-run false
```

The `-d` is for daily runs. Gets the last 2 days of rated songs and syncs them into the files. Navidrome has a `rated_at` timestamp that this utilizes.
Removing `-d` will load all files.

Need to write your navidrome db path and library path in `main.py`. Only supports one library file source.
Easy change if you need more.