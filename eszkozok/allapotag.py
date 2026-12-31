"""Állapotfájl mentése egy külön git-ágra (nem a main-re), hogy a következő futás tudja, mi történt már meg."""
import subprocess, time


def git(*p, be=None):
    return subprocess.run(['git', *p], input=be, text=True, check=True, stdout=subprocess.PIPE).stdout.strip()


def ment(ut, ag, nev, uzenet):
    fa = git('mktree', be=f'100644 blob {git("hash-object", "-w", ut)}\t{nev}\n')
    commit = git('commit-tree', fa, '-m', uzenet)
    for p in range(5):
        try:
            git('push', '-q', '-f', 'origin', f'{commit}:refs/heads/{ag}')
            return
        except subprocess.CalledProcessError:
            time.sleep(5 * (p + 1))
    raise SystemExit('Az állapotot nem sikerült elmenteni.')
