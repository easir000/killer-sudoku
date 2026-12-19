from django.http import HttpResponse
from django.template.loader import render_to_string
from weasyprint import HTML

from core.generator import generate


def generate_pdf(request):
    """
    Generates a Killer Sudoku and returns a print-ready 6x9 inch PDF.
    
    Query params:
        - level: easy | medium | hard (default: medium)
        - seed: integer (default: 42)
    """
    level = request.GET.get('level', 'medium')
    seed = request.GET.get('seed', '42')
    
    # Input validation
    if level not in ['easy', 'medium', 'hard']:
        level = 'medium'
    try:
        seed = int(seed)
    except ValueError:
        seed = 42
    
    # Generate puzzle (verified to have exactly one solution)
    puzzle = generate(level=level, seed=seed)
    
    # ---------------------------------------------------------------
    # Build flat cell list for template rendering (O(n) lookup)
    # ---------------------------------------------------------------
    # 1. Build a fast lookup: (r, c) -> cage
    cell_to_cage = {}
    for cage in puzzle['cages']:
        for cell in cage['cells']:
            cell_to_cage[cell] = cage
    
    # 2. Flatten into a list of 81 cell dicts for the template
    flat_cells = []
    for r in range(9):
        for c in range(9):
            cage = cell_to_cage.get((r, c))
            cells_in_cage = cage['cells'] if cage else []
            
            if cells_in_cage:
                min_r = min(cr for cr, cc in cells_in_cage)
                max_r = max(cr for cr, cc in cells_in_cage)
                min_c = min(cc for cr, cc in cells_in_cage)
                max_c = max(cc for cr, cc in cells_in_cage)
            else:
                min_r = max_r = r
                min_c = max_c = c
            
            flat_cells.append({
                'r': r,
                'c': c,
                'sum': cage['sum'] if (r == min_r and c == min_c) else None,
                'top': r == min_r,
                'bottom': r == max_r,
                'left': c == min_c,
                'right': c == max_c,
                'answer': puzzle['solution'][r][c],
                # 3x3 box separators (thick lines at columns 3, 6 and rows 3, 6)
                'thick_r': (c + 1) % 3 == 0 and c != 8,
                'thick_b': (r + 1) % 3 == 0 and r != 8,
            })
    
    # ---------------------------------------------------------------
    # Render HTML -> PDF via WeasyPrint
    # ---------------------------------------------------------------
    html_string = render_to_string('puzzles/print.html', {
        'flat_cells': flat_cells,
        'level': level,
        'seed': seed,
    })
    
    pdf_file = HTML(string=html_string).write_pdf()
    
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = (
        f'inline; filename="killer_sudoku_{level}_{seed}.pdf"'
    )
    return response