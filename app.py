from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


def is_valid_sudoku(board):
    """
    Validates a 9x9 Sudoku board.
    board is a list of 9 lists, each containing 9 values (0 = empty, 1-9 = filled).
    Returns a list of (row, col) pairs that are invalid.
    """
    invalid = set()

    def check_group(cells):
        seen = {}
        for (r, c) in cells:
            val = board[r][c]
            if val == 0:
                continue
            if val in seen:
                invalid.add((r, c))
                invalid.add(seen[val])
            else:
                seen[val] = (r, c)

    # Check rows
    for r in range(9):
        check_group([(r, c) for c in range(9)])

    # Check columns
    for c in range(9):
        check_group([(r, c) for r in range(9)])

    # Check 3x3 boxes
    for box_r in range(3):
        for box_c in range(3):
            cells = [
                (box_r * 3 + dr, box_c * 3 + dc)
                for dr in range(3)
                for dc in range(3)
            ]
            check_group(cells)

    return [{"row": r, "col": c} for (r, c) in invalid]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/check", methods=["POST"])
def check():
    data = request.get_json()
    board = data.get("board", [])

    if len(board) != 9 or any(len(row) != 9 for row in board):
        return jsonify({"error": "Invalid board dimensions"}), 400

    invalid_cells = is_valid_sudoku(board)

    # Check if board is fully filled and valid
    all_filled = all(board[r][c] != 0 for r in range(9) for c in range(9))
    solved = all_filled and len(invalid_cells) == 0

    return jsonify({"invalid": invalid_cells, "solved": solved})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
