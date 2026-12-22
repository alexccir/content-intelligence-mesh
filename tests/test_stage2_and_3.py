from mesh.ingest import SignalIngestor
from mesh.matrix import BuyerMatrix
from mesh.models import BuyerTrigger, ContentAsset, UseCase
from mesh.registry import ContentRegistry


def test_ingest_and_60_angle_matrix(tmp_path):
    registry = ContentRegistry(db_path=tmp_path / "matrix_test.db")
    ingestor = SignalIngestor(registry, api_key=None)
    matrix = BuyerMatrix(registry)

    grid = matrix.build_grid()
    assert len(grid) == 60

    ins1 = ingestor.ingest_from_text(
        "Our engineers get paged at 3am because our real-time market data feed drops packets.",
        source_type="support_ticket",
    )
    assert ins1.use_case == UseCase.LOW_LATENCY_INGESTION
    assert ins1.buyer_trigger == BuyerTrigger.ON_CALL_BURDEN

    blind = matrix.blind_spots()
    assert len(blind) == 1
    assert blind[0].use_case == UseCase.LOW_LATENCY_INGESTION
    assert blind[0].buyer_trigger == BuyerTrigger.ON_CALL_BURDEN

    registry.create_asset(
        ContentAsset(
            title="Zero-Drop Tick Ingestion: Eliminating 3AM Feed Alerts",
            asset_type="architecture_guide",
            use_case=UseCase.LOW_LATENCY_INGESTION,
            buyer_trigger=BuyerTrigger.ON_CALL_BURDEN,
        )
    )

    assert len(matrix.blind_spots()) == 0
    stats = matrix.summary()
    assert stats["total_angles"] == 60
    assert stats["covered_angles"] == 1
