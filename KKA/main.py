from collections import defaultdict, deque
import heapq
import itertools
import time
import os
import argparse
import csv
import sys
import tracemalloc
from typing import Set, Dict, List, Tuple, Iterable, Optional

MAX_EXPANSIONS_DEFAULT: Optional[int] = None
MAX_TIME_DEFAULT: Optional[float] = None  


def load_dictionary(word_length: int, level: str) -> Set[str]:
   
    file_map = {
        "easy": "english_words_5_to_8.txt",
        "medium": "english_words_5_to_8.txt",
        "hard": "english_words_5_to_8.txt"
    }
    path = file_map.get(level)
    if not path:
        raise ValueError(f"Unknown level '{level}'. Choose easy/medium/hard.")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dictionary file '{path}' not found.")
    words = set()
    with open(path, "r", encoding="utf-8") as f:
        for ln in f:
            w = ln.strip().lower()
            if len(w) == word_length:
                words.add(w)
    if not words:
        raise ValueError(f"No words of length {word_length} found in {path}.")
    return words


def hamming_distance(w1: str, w2: str) -> int:
    
    if len(w1) != len(w2):
        raise ValueError("hamming_distance requires equal-length strings")
    return sum(a != b for a, b in zip(w1, w2))


def build_pattern_index(dictionary: Set[str]) -> Dict[str, List[str]]:
  
    idx: Dict[str, List[str]] = defaultdict(list)
    for w in dictionary:
        for i in range(len(w)):
            pat = w[:i] + "_" + w[i+1:]
            idx[pat].append(w)
    return idx


def neighbors(word: str, pattern_index: Dict[str, List[str]]) -> Iterable[str]:
    
    seen = set()
    for i in range(len(word)):
        pat = word[:i] + "_" + word[i+1:]
        for w in pattern_index.get(pat, []):
            if w != word and w not in seen:
                seen.add(w)
                yield w


def reconstruct_path(came_from: Dict[str, str], current: str) -> List[str]:
   
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def bfs(start: str, goal: str, dictionary: Set[str],
        pattern_index: Dict[str, List[str]],
        max_expansions: Optional[int] = MAX_EXPANSIONS_DEFAULT,
        max_time: Optional[float] = MAX_TIME_DEFAULT) -> Optional[Tuple[str, List[str], int, int, float, float]]:
    
    tracemalloc.start()
    t0 = time.time()
    q = deque([start])
    came_from: Dict[str, str] = {}
    visited = {start}
    expanded = 0

    while q:
        if (max_time is not None) and (time.time() - t0 > max_time):
            break
        
        current = q.popleft()
        expanded += 1
        
        if current == goal:
            path = reconstruct_path(came_from, current)
            current_mem, peak_mem = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return ("BFS", path, len(path), expanded, time.time() - t0, peak_mem / 1024 / 1024)
        
        for nb in neighbors(current, pattern_index):
            if nb not in visited:
                visited.add(nb)
                came_from[nb] = current
                q.append(nb)
        
        if (max_expansions is not None) and (expanded >= max_expansions):
            break
    
    tracemalloc.stop()
    return None


def gbfs(start: str, goal: str, dictionary: Set[str],
         pattern_index: Dict[str, List[str]],
         max_expansions: Optional[int] = MAX_EXPANSIONS_DEFAULT,
         max_time: Optional[float] = MAX_TIME_DEFAULT) -> Optional[Tuple[str, List[str], int, int, float, float]]:
    
    tracemalloc.start()
    t0 = time.time()
    counter = itertools.count()
    pq = []
    heapq.heappush(pq, (hamming_distance(start, goal), next(counter), start))
    came_from: Dict[str, str] = {}
    closed = set()
    expanded = 0

    while pq:
        if (max_time is not None) and (time.time() - t0 > max_time):
            break
        
        _, _, current = heapq.heappop(pq)
        
        if current in closed:
            continue
        
        closed.add(current)
        expanded += 1

        if current == goal:
            path = reconstruct_path(came_from, current)
            current_mem, peak_mem = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return ("GBFS", path, len(path), expanded, time.time() - t0, peak_mem / 1024 / 1024)

        for nb in neighbors(current, pattern_index):
            if nb not in closed:
                
                if nb not in came_from:
                    came_from[nb] = current
                    heapq.heappush(pq, (hamming_distance(nb, goal), next(counter), nb))

        if (max_expansions is not None) and (expanded >= max_expansions):
            break
    
    tracemalloc.stop()
    return None


def astar(start: str, goal: str, dictionary: Set[str],
          pattern_index: Dict[str, List[str]],
          max_expansions: Optional[int] = MAX_EXPANSIONS_DEFAULT,
          max_time: Optional[float] = MAX_TIME_DEFAULT) -> Optional[Tuple[str, List[str], int, int, float, float]]:
    
    tracemalloc.start()
    t0 = time.time()
    counter = itertools.count()
    pq = []
    g_cost: Dict[str, int] = {start: 0}
    came_from: Dict[str, str] = {}
    start_f = hamming_distance(start, goal)
    heapq.heappush(pq, (start_f, next(counter), start))
    expanded = 0
    closed = set()

    while pq:
        if (max_time is not None) and (time.time() - t0 > max_time):
            break
        
        f, _, current = heapq.heappop(pq)
        
        if current in closed:
            continue
        
        closed.add(current)
        expanded += 1

        if current == goal:
            path = reconstruct_path(came_from, current)
            current_mem, peak_mem = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return ("A*", path, len(path), expanded, time.time() - t0, peak_mem / 1024 / 1024)

        g_current = g_cost.get(current, float('inf'))
        
        for nb in neighbors(current, pattern_index):
            if nb not in closed:
                tentative_g = g_current + 1
                if tentative_g < g_cost.get(nb, float('inf')):
                    g_cost[nb] = tentative_g
                    came_from[nb] = current
                    f_nb = tentative_g + hamming_distance(nb, goal)
                    heapq.heappush(pq, (f_nb, next(counter), nb))

        if (max_expansions is not None) and (expanded >= max_expansions):
            break
    
    tracemalloc.stop()
    return None


def run_all(start: str, goal: str, level: str,
            max_expansions: Optional[int] = MAX_EXPANSIONS_DEFAULT,
            max_time: Optional[float] = MAX_TIME_DEFAULT,
            save_csv: bool = True) -> List[Tuple[str, List[str], int, int, float, float]]:
   
    if len(start) != len(goal):
        raise ValueError("Start and goal must have the same length.")
    
    dictionary = load_dictionary(len(start), level)
    
   
    if start not in dictionary:
        dictionary.add(start)
    if goal not in dictionary:
        dictionary.add(goal)
    
    pattern_index = build_pattern_index(dictionary)

    algos = [bfs, gbfs, astar]
    results = []
    
    for algo in algos:
        print(f"Running {algo.__name__.upper()}...")
        try:
            res = algo(start, goal, dictionary, pattern_index, max_expansions, max_time)
        except Exception as e:
            print(f"  Error while running {algo.__name__}: {e}")
            res = None
        
        if res:
            name, path, cost, expanded, t, mem = res
            print(f"  [{name}] Path: {' -> '.join(path)}")
            print(f"  Cost: {cost}, Nodes expanded: {expanded}")
            print(f"  Time: {t:.6f}s, Memory: {mem:.4f} MB\n")
            results.append(res)
        else:
            print(f"  [{algo.__name__.upper()}] No path found (or limit/time reached).\n")
    
    if save_csv and results:
        csv_path = "results.csv"
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Algorithm", "Path", "PathLength", "NodesExpanded", "TimeSeconds", "MemoryMB"])
            for r in results:
                writer.writerow([r[0], " -> ".join(r[1]), r[2], r[3], f"{r[4]:.6f}", f"{r[5]:.4f}"])
        print(f"Results saved to {csv_path}")
    
    return results


def main():
    parser = argparse.ArgumentParser(description="Word Ladder Solver (perfected)")
    parser.add_argument("--level", choices=["easy", "medium", "hard"], 
                        help="dictionary difficulty level")
    parser.add_argument("--start", help="start word")
    parser.add_argument("--goal", help="goal word")
    parser.add_argument("--max-expansions", type=int, default=MAX_EXPANSIONS_DEFAULT,
                        help="maximum number of expansions (None = no limit)")
    parser.add_argument("--max-time", type=float, default=MAX_TIME_DEFAULT,
                        help="max seconds per algorithm (None = no limit)")
    parser.add_argument("--no-csv", action="store_true", help="don't save results.csv")
    args = parser.parse_args()

    try:
        if args.start and args.goal and args.level:
            start = args.start.strip().lower()
            goal = args.goal.strip().lower()
            level = args.level
        else:
            print("=== WORD LADDER SOLVER ===")
            level = input("Level (easy / medium / hard): ").strip().lower()
            start = input("Start word: ").strip().lower()
            goal = input("End word: ").strip().lower()

        run_all(start, goal, level, args.max_expansions, args.max_time, 
                save_csv=not args.no_csv)
    except Exception as e:
        print("Error:", e)
        sys.exit(1)


if __name__ == "__main__":
    import sys

    # Jika pengguna pakai argumen --cli, jalankan versi terminal
    if "--cli" in sys.argv:
        main()
    else:
        try:
            import gui
        except Exception as e:
            print("Gagal memuat GUI, menjalankan mode CLI...")
            print("Error:", e)
            main()
