from ortools.sat.python import cp_model

def verify(puzzle: dict) -> bool:
    model = cp_model.CpModel()
    cells = {}
    
    # 1. Variables: 9x9 grid, values 1-9
    for i in range(9):
        for j in range(9):
            cells[(i, j)] = model.NewIntVar(1, 9, f"cell_{i}_{j}")
            
    # 2. Standard Sudoku Constraints
    for i in range(9):
        model.AddAllDifferent([cells[(i, j)] for j in range(9)]) # Rows
        model.AddAllDifferent([cells[(j, i)] for j in range(9)]) # Cols
        
    for box_r in range(3):
        for box_c in range(3):
            box_cells = [cells[(box_r*3 + r, box_c*3 + c)] for r in range(3) for c in range(3)]
            model.AddAllDifferent(box_cells) # 3x3 Boxes
            
    # 3. Killer Sudoku Cage Constraints
    for cage in puzzle["cages"]:
        cage_vars = [cells[(r, c)] for r, c in cage["cells"]]
        model.Add(sum(cage_vars) == cage["sum"])
        model.AddAllDifferent(cage_vars) # No duplicates within a cage
        
    # 4. Solution Counter (Optimized: Stop at 2)
    class SolutionCounter(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()
            self.solution_count = 0
            
        def on_solution_callback(self):
            self.solution_count += 1
            if self.solution_count >= 2:
                self.StopSearch() # Critical optimization
                
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 2.0 # Fail fast if ambiguous
    counter = SolutionCounter()
    solver.SearchForAllSolutions(model, counter)
    
    return counter.solution_count == 1