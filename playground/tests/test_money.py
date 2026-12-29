from shop.money import parse_yen


def test_commas_and_symbol():
    assert parse_yen("¥1,200") == 1200


def test_full_width():
    assert parse_yen("￥１，２００") == 1200
