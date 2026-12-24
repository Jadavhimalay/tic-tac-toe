from game import choose_move, difficulty, next_streak


def display_board(board):
    border = "+-------+-------+-------+"
    empty = "|       |       |       |"
    print(border)
    for row in board:
        print(empty)
        print(f"|   {row[0]}   |   {row[1]}   |   {row[2]}   |")
        print(empty)
        print(border)


def enter_move(board):
    while True:
        try:
            move = int(input("Enter your move: "))
        except ValueError:
            print("Enter a whole number from 1 to 9.")
            continue

        if not 1 <= move <= 9:
            print("Choose a number from 1 to 9.")
            continue

        # Convert the square number to a zero-based row and column.
        row = (move - 1) // 3
        column = (move - 1) % 3
        if board[row][column] in ("X", "O"):
            print("That square is taken. Try again.")
            continue

        board[row][column] = "O"
        return


def make_list_of_free_fields(board):
    free = []
    for row in range(3):
        for column in range(3):
            if board[row][column] not in ("X", "O"):
                free.append((row, column))
    return free


def victory_for(board, sign):
    for i in range(3):
        if board[i][0] == board[i][1] == board[i][2] == sign:
            return True
        if board[0][i] == board[1][i] == board[2][i] == sign:
            return True

    # Check both diagonals.
    return (board[0][0] == board[1][1] == board[2][2] == sign or
            board[0][2] == board[1][1] == board[2][0] == sign)


def draw_move(board, level="Normal"):
    if make_list_of_free_fields(board):
        number = choose_move(board, level)
        row, column = divmod(number - 1, 3)
        board[row][column] = "X"


def play_round(streak=0):
    level = difficulty(streak)
    print("Difficulty:", level)
    board = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    draw_move(board, level)
    display_board(board)
    turn = "O"

    while True:
        if turn == "O":
            enter_move(board)
        else:
            print("Computer's move:")
            draw_move(board, level)

        display_board(board)
        if victory_for(board, turn):
            return turn
        if not make_list_of_free_fields(board):
            return "tie"

        turn = "X" if turn == "O" else "O"


def main():
    print("TIC-TAC-TOE")
    print("You are O. The computer is X. Choose a numbered square.")
    streak = 0
    scores = {"O": 0, "X": 0, "tie": 0}
    messages = {"O": "You won!", "X": "Computer won!", "tie": "It's a tie!"}

    while True:
        result = play_round(streak)
        streak = next_streak(streak, result)
        scores[result] += 1
        print(messages[result])
        print("Win streak:", streak)
        print(f"You: {scores['O']} | Computer: {scores['X']} | Ties: {scores['tie']}")

        answer = input("Play again? (y/n): ").strip().lower()
        while answer not in ("y", "yes", "n", "no"):
            answer = input("Please enter y or n: ").strip().lower()
        if answer in ("n", "no"):
            break


if __name__ == "__main__":
    main()
