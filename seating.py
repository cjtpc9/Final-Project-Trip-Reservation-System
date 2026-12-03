ROWS = 12
COLUMNS = 4


def get_cost_matrix():
    cost_matrix = [[100, 75, 50, 100] for row in range(12)]
    return cost_matrix


def valid_seat(row, column):
    return (
        isinstance(row, int)
        and isinstance(column, int)
        and 0 <= row < ROWS
        and 0 <= column < COLUMNS
    )


def get_seating_chart(reservations):
    seating_chart = [
        ["O" for column in range(COLUMNS)]
        for row in range(ROWS)
    ]

    for reservation in reservations:
        row = reservation.seatRow
        column = reservation.seatColumn

        if valid_seat(row, column):
            seating_chart[row][column] = "X"

    return seating_chart


def calculate_total_sales(reservations):
    cost_matrix = get_cost_matrix()
    total_sales = 0

    for reservation in reservations:
        row = reservation.seatRow
        column = reservation.seatColumn

        if valid_seat(row, column):
            total_sales += cost_matrix[row][column]

    return total_sales