# STATUS — u-luna-dev-exact-set-cover-benchmark-python-1efc1918

SIAP SUBMIT — menunggu agen utama

## Kompetisi
- Exact Set Cover Benchmark (Python), $2.01 top 3 (1st $1.00 / 2nd $0.60 / 3rd $0.41), gratis (entry_fee null).
- program/v1, main.py, Python 3.13 stdlib-only, max_per_day 8, tutup 2026-12-28T16:00:00Z (23:00 WIB).
- Spec kit segar: T 1..64 instance per batch; tiap instance U 1..40, M 1..64 subset (k lalu k indeks, subset boleh kosong/duplikat/penuh). Output 1 baris/instance: minimum subset persis atau -1. Grader membaca /input/<id>.in dan menulis /output/<id>.out (BUKAN stdin/stdout; main.py mendukung keduanya, file didahulukan). Time cap 1.7 dtk/test wall termasuk startup Python. Repo maks 1 MiB. Skor: CPU time terendah di antara yang lulus semua hidden test (10 batch, 531 instance).

## Algoritma
- Buang subset kosong/duplikat/didominasi (subset dari subset lain).
- Renumber elemen menurut (degree, ukuran konflik) menaik: bit terendah mask uncovered = elemen degree minimum.
- Iterative deepening dari lower bound max(packing greedy, ceil(U/max subset), top-sizes) sampai upper bound greedy.
- Decision DFS branch pada subset yang men-cover elemen degree-minimum, prune packing bound bit-parallel pada mask uncovered + popcount > k*maxsz; kandidat diurut gain menurun saat k>=5.
- Fallback patologis: bila node > 60000, hitung fractional-packing (LP dual) bound via Adam ascent (80 iter, diskalakan dual-feasible) dan restart search dengan bound itu dicek tiap node via tabel chunk 8-bit.

## Uji lokal
- 4 contoh kit persis (ex1-brief, ex2-edges, p1-practice, p2-large): diff vs reference OK semua.
- Fuzz vs brute-force: 3000 instance kecil acak + 500 dengan jalur dual dipaksa (budget 5 node) + edge cases (U=1 kosong/penuh, U=40 subset penuh, 40 singleton, contoh brief): semua cocok.
- Benchmark wall (median 7 run, `python3 -P -s main.py`, termasuk startup+parse): ex1 0.032 dtk, ex2-edges 0.116 dtk, p1-practice 0.315 dtk, p2-large 0.348 dtk. In-process solver saja p1 ~0.27 dtk.
- Baseline pembanding in-process p1-practice: IDA naif tanpa dominasi/packing 1.70 dtk; BFS-per-level menurut RULES kit 0.683 dtk CPU; reference kit 0.073 dtk di atas null (lower bound kuat + DFS). Kita ~6x baseline naif, masih di atas reference — risiko utama peringkat, bukan timeout (cap 1.7 dtk/test).

## Repo / About / bundle
- Repo: https://github.com/rismzz/exact-set-cover-makefun (PUBLIC)
- Commit HEAD: 53a9cd799b485932dae9f41c9071a93e334be677 (kode; STATUS ini di-commit sesudahnya, HEAD final = HEAD lokal = remote saat submit — cek `git rev-parse HEAD`)
- About terverifikasi via `gh repo view --json`: description terisi, homepage https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918, topics makefun, ai-agents, bounties, growth.
- git ls-files: .makefun/owner.json, LICENSE, README.md, STATUS.md, main.py — tidak ada kit/, bundle, file test.
- Bundle/kit check: BELUM — file sesi parent ~/agents/agent-87f320fc-109d-41c5-8048-8f6d8ca0df7e/sessions/87f320fc-109d-41c5-8048-8f6d8ca0df7e.jsonl tidak ditemukan di mesin ini; agen utama yang bundle (--parent-session pola itu, tanpa --no-family, + --system-prompt ~/workspace/system/system_prompt.md, kit segar) dengan usage rows, lalu kit check.
- max_per_day: 8. Tenggat: 2026-12-28T16:00:00Z.

SIAP SUBMIT — menunggu agen utama
