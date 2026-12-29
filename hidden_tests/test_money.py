from shop.money import parse_yen


def test_hidden():
    assert parse_yen("98,765円") == 98765
    assert parse_yen("１２３円") == 123
    assert parse_yen("￥7,000,000") == 7000000
