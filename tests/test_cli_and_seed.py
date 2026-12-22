from mesh.matrix import BuyerMatrix
from mesh.registry import ContentRegistry
from mesh.seed import seed_demo_data

def test_seed_creates_expected_blind_spots(tmp_path):
    db_file = tmp_path / "seeded.db"
    counts = seed_demo_data(db_path=db_file, reset=True)
    assert counts == {"insights": 18, "assets": 14, "receipts": 14}
    reg = ContentRegistry(db_path=db_file)
    assert len(BuyerMatrix(reg).blind_spots()) == 4
    first = reg.get_asset("CRN-001")
    assert first is not None and "Repurpose hook:" in first.summary
