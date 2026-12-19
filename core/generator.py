import random
from core.verifier import verify

def _generate_full_grid(rng):
    """Generates a valid, fully solved 9x9 Sudoku grid using backtracking."""
    grid = [[0]*9 for _ in range(9)]
    
    def is_safe(r, c, num):
        for i in range(9):
            if grid[r][i] == num or grid[i][c] == num:
                return False
        start_r, start_c = 3 * (r // 3), 3 * (c // 3)
        for i in range(3):
            for j in range(3):
                if grid[start_r + i][start_c + j] == num:
                    return False
        return True

    def solve():
        for r in range(9):
            for c in range(9):
                if grid[r][c] == 0:
                    nums = [1, 2, 3, 4, 5, 6, 7, 8, 9]
                    rng.shuffle(nums)
                    for num in nums:
                        if is_safe(r, c, num):
                            grid[r][c] = num
                            if solve():
                                return True
                            grid[r][c] = 0
                    return False
        return True

    solve()
    return grid

def generate(level: str, seed: int) -> dict:
    # prob_size_1 is the chance a cage is just 1 cell (acts as a "given" clue)
    # Hard mode has fewer total cages (more complex shapes) but similar given density
    configs = {
        "easy": (15, 25, 3, 0.6),      # 60% size-1, small cages, many clues
        "medium": (10, 18, 5, 0.3),    # 30% size-1, medium cages, balanced
        "hard": (8, 15, 5, 0.3)        # 30% size-1, fewer cages (more complex), max size 5
    }
    min_c, max_c, max_size, prob_size_1 = configs.get(level, configs["medium"])
    
    for attempt in range(1000): # Increased to 1000 for hard mode reliability
        current_seed = seed * 1000 + attempt
        rng = random.Random(current_seed)
        
        grid = _generate_full_grid(rng)
        
        assigned = [[False]*9 for _ in range(9)]
        cages = []
        
        for r in range(9):
            for c in range(9):
                if not assigned[r][c]:
                    # Determine cage size
                    if rng.random() < prob_size_1:
                        size = 1
                    else:
                        size = rng.randint(2, max_size)
                        
                    cage_cells = [(r, c)]
                    assigned[r][c] = True
                    
                    inner_attempts = 0
                    while len(cage_cells) < size and inner_attempts < 20:
                        inner_attempts += 1
                        neighbors = []
                        for cr, cc in cage_cells:
                            for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                                nr, nc = cr + dr, cc + dc
                                if 0 <= nr < 9 and 0 <= nc < 9 and not assigned[nr][nc]:
                                    neighbors.append((nr, nc))
                        
                        if neighbors:
                            nr, nc = rng.choice(neighbors)
                            cage_cells.append((nr, nc))
                            assigned[nr][nc] = True
                            
                    cage_sum = sum(grid[cr][cc] for cr, cc in cage_cells)
                    cages.append({"cells": cage_cells, "sum": cage_sum})
        
        puzzle = {"grid_size": 9, "cages": cages, "solution": grid}
        
        if verify(puzzle):
            return puzzle
            
    raise RuntimeError(f"Failed to generate unique {level} puzzle after 1000 attempts.")