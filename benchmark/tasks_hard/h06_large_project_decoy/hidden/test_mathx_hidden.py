from inventory.utils.mathx import round_half_up
from inventory.reorder import reorder_qty


def test_round_half_up():
    assert [round_half_up(x) for x in (0.5, 1.5, 2.5, 3.4, 3.6, 0.0)] == [1, 2, 3, 3, 4, 0]
    assert isinstance(round_half_up(2.5), int)


def test_imported_supplier():
    # 1/day * (21 + 3) = 24 needed, packs of 16 -> 1.5 packs -> 2 packs
    assert reorder_qty([1], on_hand=0, pack_size=16, supplier_type="imported") == 32
