from mesh.matrix import BuyerMatrix
from mesh.registry import ContentRegistry
from mesh.seed import seed_demo_data

def test_seed_creates_expected_blind_spots(tmp_path):
    db_file = tmp_path / "seeded.db"
    counts = seed_demo_data(db_path=db_file, reset=True)
    assert counts == {"insights": 8, "assets": 5, "receipts": 5}

    reg = ContentRegistry(db_path=db_file)
    matrix = BuyerMatrix(reg)
    assert len(matrix.blind_spots()) == 3
