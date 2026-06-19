from __future__ import annotations

from traffic_system.simulator.simulate import _target_vehicle_count


def test_vehicle_count_grows_smoothly_from_start() -> None:
    values = [
        _target_vehicle_count(
            elapsed_seconds=second,
            initial_count=2,
            growth_per_second=3.0,
            vehicle_limit=10_000,
        )
        for second in (0, 1, 2, 3, 10)
    ]

    assert values == [2, 5, 8, 11, 32]


def test_vehicle_count_respects_configured_limit() -> None:
    assert (
        _target_vehicle_count(
            elapsed_seconds=9999,
            initial_count=2,
            growth_per_second=3.0,
            vehicle_limit=100,
        )
        == 100
    )
