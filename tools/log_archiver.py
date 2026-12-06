"""
Capture Victoria 3's debug.log continuously, so a long run does not lose its
own beginning.

The problem
-----------
The game rotates debug.log at ~512KB DURING a session, keeping only
debug.1.log..debug.5.log. That caps total capture at roughly 3MB per session.
The 2026-09-15 calibrate run produced 2.8MB for THREE in-game years and came
within a hair of overflowing; the planned ten-year measure run would produce
something like 9-10MB and would silently discard its earliest years. The loss
is invisible -- you get a complete-looking report of the wrong window. That
already happened once in miniature: the report read only debug.log and saw 762
of 7,842 lines.

The fix
-------
Every line the game writes passes through debug.log before rotation moves it,
so tailing that one file captures everything. On each poll we check that
debug.log is still the file we were reading (file id, size, and the bytes
before our position). When it is not, we find our file among debug.1..5,
copy what it gained since the last poll plus every newer rotated file, and
carry on from the start of the new debug.log. A burst that rotates the file
several times between two polls is therefore recovered in full; only more
than 5 rotations in one poll loses lines, and that prints a GAP. Simulated
in tools/test_log_archiver.py. The run's summary says how rotations were seen
("file id changed" means the game rotates by renaming).

Run this BEFORE launching the game and leave it running:

    python tools/log_archiver.py

It writes an append-only `debug.log` into its own directory, which means every
existing tool works against it unchanged:

    python tools/scan_logs.py --census --logs-dir <the path it prints>

Stop it with Ctrl+C when you quit the game.

To continue the same campaign in a new game session, keep one archive:

    python tools/log_archiver.py --append
"""
import argparse
import sys
import time
from pathlib import Path

from vic3_paths import VIC3_USER_DIR

DEFAULT_SRC = (VIC3_USER_DIR
               / "logs" / "debug.log")
DEFAULT_OUT = (VIC3_USER_DIR
               / "logs" / "census_archive")


KEEP = 5      # the game keeps debug.1.log .. debug.5.log
TAIL = 256    # bytes remembered to recognise our file after a rotation


class Tailer:
    """Follow one rotating log file and append every complete line to `handle`.

    A burst can rotate the file more than once between two polls (the PME
    building snapshot writes ~375 KB for Russia in one second, and the game
    rotates at ~512 KB). So a rotation is not detected by size alone, and the
    lines are recovered from every rotated file in between, oldest first.

    Our file is recognised by its file id (st_ino) when the game rotates by
    renaming, and by the bytes just before `pos` matching what we last
    committed when it rotates by copy and truncate. If neither finds it among
    debug.1..debug.5, the lines in between are lost and a GAP is printed.
    """

    def __init__(self, src: Path, handle, pos: int, quiet: bool = False):
        self.src, self.handle, self.quiet = src, handle, quiet
        self.pos = pos
        self.ino = None
        self.tail = b""
        self.rotations = self.recovered = self.written = self.gaps = 0
        self.reasons = {}   # how each rotation was seen: tells rename from truncate
        try:
            st = src.stat()
            self.ino = st.st_ino or None
            if pos:
                with src.open("rb") as f:
                    f.seek(max(0, pos - TAIL))
                    self.tail = f.read(pos - max(0, pos - TAIL))
        except FileNotFoundError:
            pass

    def _rotated(self, i: int) -> Path:
        return self.src.with_name(f"{self.src.stem}.{i}{self.src.suffix}")

    def _is_ours(self, path: Path, st) -> bool:
        """True if `path` is the file we were reading, up to `pos`."""
        if st.st_size < self.pos:
            return False
        if self.tail:
            with path.open("rb") as f:
                f.seek(self.pos - len(self.tail))
                return f.read(len(self.tail)) == self.tail
        # Nothing committed from this file yet: only the file id can tell.
        return self.ino is not None and st.st_ino == self.ino

    def _commit(self, data: bytes, recovered: bool = False):
        if not data:
            return
        self.handle.write(data)
        self.handle.flush()
        self.written += len(data)
        if recovered:
            self.recovered += len(data)

    def _recover(self):
        """Copy what was written after `pos` from the rotated files."""
        found = None
        for i in range(1, KEEP + 1):
            p = self._rotated(i)
            try:
                st = p.stat()
                if self._is_ours(p, st):
                    found = i
                    break
            except OSError:
                continue
        if found is None:
            # Before our first line the file is the previous session's, which
            # the game may simply truncate at launch: nothing of ours is lost.
            if self.written and (self.pos or self.tail):
                self.gaps += 1
                print(f"  GAP: rotation {self.rotations}: our file is not among "
                      f"{self._rotated(1).name}..{self._rotated(KEEP).name}; "
                      f"lines written since the last poll are lost")
            return
        data = b""
        try:
            with self._rotated(found).open("rb") as f:
                f.seek(self.pos)
                data = f.read()
            for i in range(found - 1, 0, -1):
                data += self._rotated(i).read_bytes()
        except OSError as e:
            self.gaps += 1
            print(f"  GAP: rotation {self.rotations}: reading rotated files "
                  f"failed ({e})")
            return
        if data and not data.endswith(b"\n"):
            data += b"\n"
        self._commit(data, recovered=True)
        if not self.quiet:
            print(f"  [rotation {self.rotations}: recovered {len(data) / 1024:.0f}"
                  f" KB from {found} rotated file(s), found as "
                  f"{self._rotated(found).name}]")

    def poll(self):
        try:
            st = self.src.stat()
        except FileNotFoundError:
            return
        size = st.st_size
        reason = None
        if self.ino is not None and st.st_ino != self.ino:
            reason = "file id changed"      # renamed away and replaced
        elif size < self.pos:
            reason = "file shrank"          # truncated in place
        elif self.tail:
            try:
                with self.src.open("rb") as f:
                    f.seek(self.pos - len(self.tail))
                    if f.read(len(self.tail)) != self.tail:
                        reason = "content changed"  # truncated, then refilled
            except OSError:
                return
        if reason:
            self.rotations += 1
            self.reasons[reason] = self.reasons.get(reason, 0) + 1
            self._recover()
            self.pos = 0
            self.tail = b""
            self.ino = st.st_ino or None

        if size > self.pos:
            with self.src.open("rb") as f:
                f.seek(self.pos)
                chunk = f.read(size - self.pos)
            # Only commit up to the last COMPLETE line, and leave the rest
            # for the next poll. Without this, a rotation landing while a
            # line is half-written loses that line's tail: the 1836-1846
            # run dropped 3 of 7,109 firings for one key that way, which
            # showed up as a cross-check disagreement against an
            # independent logger.
            cut = chunk.rfind(b"\n") + 1
            if cut:
                self._commit(chunk[:cut])
                self.pos += cut
                self.tail = (self.tail + chunk[:cut])[-TAIL:]


def archive(src: Path, out_dir: Path, poll: float, quiet: bool, append: bool = False) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "debug.log"
    # Start clean: a stale archive silently merged with a new run would be
    # worse than no archive at all. --append is the one exception: the same
    # campaign continued in a new game session (the PME report keeps only the
    # branch the player kept, so the reload into this session is handled).
    if append and dest.exists():
        print(f"appending to the existing archive ({dest.stat().st_size / 1024 / 1024:.1f} MB)")
    elif dest.exists():
        backup = out_dir / "debug.previous.log"
        dest.replace(backup)
        if not quiet:
            print(f"existing archive moved aside -> {backup.name}")

    print(f"source : {src}")
    print(f"archive: {dest}")
    print("Leave this running, launch the game, and Ctrl+C when you quit.\n")

    # Start at the CURRENT end of file, like `tail -f`. The debug.log sitting
    # there now is the previous session's leftover; archiving it would silently
    # merge two runs into one analysis. The game truncates the file when it
    # launches, which we detect as a rotation and follow from byte zero.
    try:
        pos = src.stat().st_size
    except FileNotFoundError:
        pos = 0
    if pos and not quiet:
        print(f"skipping {pos / 1024:.0f} KB of pre-existing log "
              f"(previous session); capturing from here on.\n")
    t = Tailer(src, dest.open("ab"), pos, quiet)
    last_report = 0.0
    try:
        while True:
            t.poll()
            now = time.time()
            if not quiet and now - last_report > 10:
                last_report = now
                print(f"  captured {t.written / 1024 / 1024:.1f} MB, "
                      f"{t.rotations} rotation(s)")
            time.sleep(poll)
    except KeyboardInterrupt:
        print()
    finally:
        t.handle.close()

    print(f"captured {t.written / 1024 / 1024:.2f} MB across {t.rotations} "
          f"rotation(s); {t.recovered / 1024:.0f} KB recovered from rotated files")
    if t.reasons:
        print("rotations seen as: " + ", ".join(f"{k} x{v}" for k, v in t.reasons.items()))
    if t.gaps:
        print(f"WARNING: {t.gaps} rotation(s) could not be traced to a rotated "
              f"file: the archive has a hole at each one (see the GAP lines).")
    print(f"archive: {dest}")
    if t.rotations == 0 and t.written:
        print("No rotation happened -- the plain logs folder would have been")
        print("enough this time, but the archive is still the complete record.")
    print()
    print("Read it with:")
    print(f"  python tools/scan_logs.py --census --logs-dir \"{out_dir}\"")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC,
                    help="the game's live debug.log")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT,
                    help="directory to write the append-only archive into")
    ap.add_argument("--poll", type=float, default=0.5,
                    help="seconds between checks (default 0.5; rotation took "
                         "1-2 minutes on the calibrate run, so this is ample)")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--append", action="store_true",
                    help="continue the existing archive instead of moving it "
                         "aside (the same campaign in a new game session)")
    args = ap.parse_args()
    return archive(args.src, args.out, args.poll, args.quiet, args.append)


if __name__ == "__main__":
    sys.exit(main())
