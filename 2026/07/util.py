def solve(equations):
    names = sorted({n for coeffs, _ in equations for n in coeffs})
    idx = {n: i for i, n in enumerate(names)}
    n = len(names)
    m = len(equations)

    A = [[0.0] * n for _ in range(m)]
    b = [0.0] * m
    for r, (coeffs, rhs) in enumerate(equations):
        for name, coef in coeffs.items():
            A[r][idx[name]] += coef
        b[r] = rhs

    # Gaussian elimination with partial pivoting
    h = 0  # pivot row
    for col in range(n):
        # find pivot
        pivot = max(range(h, m), key=lambda r: abs(A[r][col]), default=None)
        if pivot is None or abs(A[pivot][col]) < 1e-12:
            continue
        # swap
        A[h], A[pivot] = A[pivot], A[h]
        b[h], b[pivot] = b[pivot], b[h]
        # eliminate
        for r in range(m):
            if r != h and A[r][col]:
                factor = A[r][col] / A[h][col]
                for c in range(col, n):
                    A[r][c] -= factor * A[h][c]
                b[r] -= factor * b[h]
        h += 1
        if h == m:
            break

    # read solution (free variables stay absent → treated as 0)
    expr = {}
    for i in range(min(h, n)):
        # find the pivot column for this row
        pivot_col = next((c for c in range(n) if abs(A[i][c]) > 1e-12), None)
        if pivot_col is not None:
            expr[names[pivot_col]] = b[i] / A[i][pivot_col]
    return expr
