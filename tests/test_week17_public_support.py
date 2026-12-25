from runners.drive.cards import week17_public_support as audit


def test_membership_floor():
    x = set(range(33))
    assert audit.supported(x, [set(range(22)), set(range(11,33))])
    assert not audit.supported(x, [set(range(22)), set(range(12,33))])
    assert not audit.supported(x, [set(range(10))])
    assert not audit.supported(x, [set(range(11,34))])


def test_missing_token_and_owner():
    for u in audit.UNITS:
        assert audit.fixture(u)['eligibility']
    x = [(i, i, 1, True) for i in range(6)]
    assert not audit.windows(x)[0]
    x[2] = (2, 2, 2, False)
    assert not audit.windows(x)[0]
    x[2] = (2, 2, 2, True)
    assert audit.windows(x) == (1, {1}, {2})
    x[0] = (0, 0, 1, False)
    assert not audit.windows(x)[0]
