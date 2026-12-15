
import pytest

from app.policies import check_refund_eligibility


@pytest.mark.parametrize(
    "days, expected",
    [
        (2, True),
        (7, True),
        (8, False),
        (15, False),
        (30, False),
    ]
)
def test_refund_eligibility(days, expected):
    result = check_refund_eligibility(days)

    assert result == expected


def test_negative_purchase_days():
    with pytest.raises(ValueError):
        check_refund_eligibility(-1)
