from inventory.reorder import reorder_qty


def test_nothing_needed():
    assert reorder_qty([1, 1, 1], on_hand=100, pack_size=10) == 0


def test_whole_packs():
    # demand 2/day * 10 days = 20 needed, packs of 10 -> 2 packs
    assert reorder_qty([2, 2], on_hand=0, pack_size=10) == 20


def test_half_pack_rounds_up():
    # demand 5/day * 10 days = 50 needed, 0 on hand, packs of 20 -> 2.5 packs -> 3 packs
    assert reorder_qty([5, 5], on_hand=0, pack_size=20) == 60
