"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

import re

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat = text.strip().upper()
    match = re.fullmatch(r"(?:[1-9]|[1-3][0-9]|40)[A-F]", seat)
    if match is None:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return int(seat[:-1]), seat[-1]


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    normalized_name = name.strip().casefold()
    for rank, group_name in enumerate(GROUPS):
        if normalized_name == group_name.casefold():
            return rank
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    normalized_ticket = ticket.strip().upper()
    if re.fullmatch(r"VJ[0-9]{4}", normalized_ticket) is None:
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")

    for passenger in passengers:
        if passenger[0].upper() == normalized_ticket:
            raise ValueError(f"Hành khách đã check-in: {normalized_ticket}")

    normalized_group_rank = group_rank(group)
    normalized_seat = seat.strip().upper()
    row, letter = parse_seat(normalized_seat)
    normalized_seat = f"{row}{letter}"

    for passenger in passengers:
        if passenger[2].strip().upper() == normalized_seat:
            raise ValueError(f"Ghế {normalized_seat} đã có người")

    passengers.append([normalized_ticket, GROUPS[normalized_group_rank], normalized_seat])
    return normalized_ticket


def _passenger_key(passenger):
    """Khóa xếp: nhóm tăng dần, hàng giảm dần, chữ ghế tăng dần."""
    rank = group_rank(passenger[1])
    row, letter = parse_seat(passenger[2])
    return rank, -row, letter


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    ordered_passengers = [passenger[:] for passenger in passengers]

    for index in range(1, len(ordered_passengers)):
        current_passenger = ordered_passengers[index]
        current_key = _passenger_key(current_passenger)
        position = index - 1

        while position >= 0 and _passenger_key(ordered_passengers[position]) > current_key:
            ordered_passengers[position + 1] = ordered_passengers[position]
            position -= 1

        ordered_passengers[position + 1] = current_passenger

    return ordered_passengers


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    passenger_count = len(passengers)
    try:
        passenger_limit = int(k_text.strip())
    except ValueError:
        raise ValueError(f"Số khách phải từ 1 đến {passenger_count}") from None

    if passenger_limit < 1 or passenger_limit > passenger_count:
        raise ValueError(f"Số khách phải từ 1 đến {passenger_count}")

    ordered_passengers = boarding_order(passengers)
    boarded_passengers = ordered_passengers[:passenger_limit]
    boarded_tickets = [passenger[0] for passenger in boarded_passengers]
    boarded_ticket_set = set(boarded_tickets)
    passengers[:] = [
        passenger for passenger in passengers
        if passenger[0] not in boarded_ticket_set
    ]
    return boarded_tickets
