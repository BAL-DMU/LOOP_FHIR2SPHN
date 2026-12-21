"""
Regression test for transforming large Bundles with BundleToLoopSphn.map

matchbox v5.0.0 (org.hl7.fhir.core 7.0.8) aborts a $transform after 1,000,000
executed rules or 60 seconds. Neither limit is configurable, so large Bundles that
worked with matchbox v4.1.21 fail with:

    The transform ran more than 1000000 rules (groups calling groups too many times?)

This test is EXPECTED TO FAIL on matchbox v5.0.0 until the limits can be raised.
"""

from tests.maps.test_observation_vital_sign_to_measurement import make_vital_sign

HEART_RATE_PROFILE = "http://hl7.org/fhir/StructureDefinition/heartrate"

# One heart rate Observation needs about 33 rules, so 1,000,000 rules are reached at
# just over 30,000 entries (measured). 40,000 leaves a margin for changes to the maps.
OBSERVATION_COUNT = 40_000


def test_large_bundle_is_transformed_completely(
    transform_bundle, make_bundle, base_patient
):
    """Every Observation of a large Bundle ends up as a measurement."""
    observations = [
        make_vital_sign(
            obs_id=f"obs-{i}", profile=HEART_RATE_PROFILE, value=72, unit="/min"
        )
        for i in range(OBSERVATION_COUNT)
    ]

    result = transform_bundle(make_bundle(base_patient, *observations))

    # Compare counts first: a diff of two huge sets is unreadable (and slow) in pytest.
    ids = {m["id"] for m in result["content"]["HeartRateMeasurement"]}
    assert len(ids) == OBSERVATION_COUNT
    missing = {f"Observation/obs-{i}" for i in range(OBSERVATION_COUNT)} - ids
    assert not missing, f"{len(missing)} missing, e.g. {sorted(missing)[:5]}"
