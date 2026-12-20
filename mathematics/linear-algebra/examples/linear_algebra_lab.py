"""Recompute the numbers that come back throughout the Puddleton linear algebra course.

Standard library only. The lessons explain why each result holds; this file
just checks the arithmetic of the shared story facts listed in WRITING_GUIDE.md.
Run it from the repository root:

    python3 mathematics/linear-algebra/examples/linear_algebra_lab.py
"""
from fractions import Fraction

SCREEN = ((2, 1), (1, -1))       # Ada's wall screen: east -> (2, 1), north -> (1, -1)
STRETCH = ((2, 1), (1, 2))       # stretch mode
QUARTER_TURN = ((0, -1), (1, 0))  # 90 degrees anticlockwise
# Weather transitions; column j says where today's state j goes (rain, sun).
WEATHER = ((Fraction(8, 10), Fraction(5, 10)),
           (Fraction(2, 10), Fraction(5, 10)))
PRICES = (2, 1, 3)               # bun, cookie, muffin in pounds
ORDERS = ((2, 3, 1), (1, 1, 1), (1, 0, 2))  # John, Ada, Rosa: buns, cookies, muffins


def add(u, v):
    return tuple(a + b for a, b in zip(u, v))


def scale(alpha, v):
    return tuple(alpha * a for a in v)


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def matrix_vector(A, v):
    return tuple(dot(row, v) for row in A)


def matrix_product(A, B):
    columns = list(zip(*B))
    return tuple(tuple(dot(row, column) for column in columns) for row in A)


def determinant2(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def inverse2(A):
    det = Fraction(determinant2(A))
    if det == 0:
        raise ValueError("a matrix with determinant 0 squashes the plane and has no inverse")
    return ((A[1][1] / det, -A[0][1] / det), (-A[1][0] / det, A[0][0] / det))


def stationary2(M):
    """Long-run distribution of a two-state chain whose columns sum to 1."""
    leave_first, leave_second = M[1][0], M[0][1]
    total = leave_first + leave_second
    return (leave_second / total, leave_first / total)


def show(vector):
    return "(" + ", ".join(str(x) for x in vector) + ")"


if __name__ == "__main__":
    print("treasure = 2 skips + 1 step:", add(scale(2, (1, 1)), (1, 0)))
    print("screen shows Kit's swipe (3, 2) as:", matrix_vector(SCREEN, (3, 2)))
    print("det(screen) =", determinant2(SCREEN))
    print("undo machine turns (8, 1) back into:", show(matrix_vector(inverse2(SCREEN), (8, 1))))
    print("Bakery bills (John, Ada, Rosa):", matrix_vector(ORDERS, PRICES))
    print("stretch mode on (1, 1) and (1, -1):",
          matrix_vector(STRETCH, (1, 1)), matrix_vector(STRETCH, (1, -1)))
    print("long-run (rain, sun):", show(stationary2(WEATHER)))
