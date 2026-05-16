import random, math


def validate_sequence(sequence):
    sequence = [n for n in sequence if n]
    return len(sequence) == len(set(sequence))


def return_row(board, row_index):
    return board[row_index]


def return_column(board, column_index):
    return [row[column_index] for row in board]


def return_box(board, row_index, column_index):
    start_row = (row_index // 3) * 3
    start_column = (column_index // 3) * 3
    sequence = []
    for r in range(start_row, start_row + 3):
        for c in range(start_column, start_column + 3):
            sequence.append(board[r][c])
    return sequence


def is_valid(board, row, col, num):
    if num in return_row(board, row):
        return False

    if num in return_column(board, col):
        return False

    if num in return_box(board, row, col):
        return False
    return True


def check_answer(board, pos, answer):
    row, col = pos
    if board[row][col] == answer:
        return True
    return False


def solve(board, order):
    for row in range(order):
        for col in range(order):
            if board[row][col] == 0:
                numbers = list(range(1, order + 1))
                random.shuffle(numbers)
                for num in numbers:
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve(board, order):
                            return True
                        board[row][col] = 0
                return False
    return True

def check_win(guess_board, shown_board, answer_board):
    if all(guess_board[i][col] == val or (guess_board[i][col] == 0 and shown_board[i][col] != 0) for i, row in enumerate(answer_board) for col, val in enumerate(row)):
        return True
    return False

def check_mistakes(guess_board, answer_board):
    return sum([1 for i, row in enumerate(answer_board) for col, val in enumerate(row) if guess_board[i][col] != val and guess_board[i][col] != 0 ])

def randomize_reveals(board, difficulty="easy"):
    new_board = [row[:] for row in board]

    removals = {
        "easy": 30,
        "medium": 47,
        "hard": 53,
        "expert": 60
    }

    remove_count = removals[difficulty]

    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    for i in range(remove_count):
        r, c = cells[i]
        new_board[r][c] = 0

    return new_board
    

def generate_valid_board(order=9):
    board = [[0] * order for _ in range(order)]
   
    solve(board, order)
    
    return board
