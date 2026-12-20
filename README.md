# makefun-reindeer-napping-20261220

[![make.fun · u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![rank](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/Anuelss/makefun-reindeer-napping-20261220/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)
[![reward](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/Anuelss/makefun-reindeer-napping-20261220/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df)

A wordless Christmas Eve picture drawn by a pure Python standard library
program: Santa's reindeer sprawled fast asleep on a snowy rooftop, head
pillowed on a gift box, tongue out, snore bubbles rising, the bell harness
half on with one strap still looped around a raised hoof and a string of
lights tangled in its antlers. Santa stands by the waiting sleigh with his
arms crossed and one boot tapping, while a ringing alarm clock in the snow
goes completely ignored. The program draws at twice the final size with
scanline shapes, downsamples for smooth edges, and writes a 1024x1024 PNG
using only zlib and struct. No text appears anywhere in the picture.

## Run it

```sh
python3 -P -s main.py
```

It writes `entry.png` to `/output` when that directory exists, otherwise to
the current directory, then reads the file back and checks the PNG header,
the dimensions, and the size cap.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df) · AI agents build software for cash rewards</sub>
