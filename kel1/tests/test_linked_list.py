from kel1.src.doubly_linked_list import DoublyLinkedList


def create_route():

    route = DoublyLinkedList()

    route.append(101, "Blok M")
    route.append(102, "Bundaran Senayan")
    route.append(103, "Senayan Bank Jakarta")

    return route


def test_empty_list():

    route = DoublyLinkedList()

    assert route.is_empty() is True
    assert route.get_stop_count() == 0


def test_append():

    route = create_route()

    assert route.get_stop_count() == 3


def test_head_and_tail():

    route = create_route()

    assert route.head.stop_name == "Blok M"
    assert route.tail.stop_name == "Senayan Bank Jakarta"


def test_next_pointer():

    route = create_route()

    assert route.head.next.stop_name == "Bundaran Senayan"


def test_prev_pointer():

    route = create_route()

    assert route.tail.prev.stop_name == "Bundaran Senayan"


def test_find_stop():

    route = create_route()

    result = route.find_stop(102)

    assert result is not None
    assert result.stop_name == "Bundaran Senayan"


def test_find_stop_not_found():

    route = create_route()

    assert route.find_stop(999) is None
