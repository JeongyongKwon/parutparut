CREATE TABLE IF NOT EXISTS parking (
    parking_id INTEGER PRIMARY KEY CHECK(parking_id > 0),
    kakao_id TEXT UNIQUE CHECK(kakao_id IS NULL OR length(trim(kakao_id)) > 0),
    name TEXT NOT NULL CHECK(length(trim(name)) > 0),
    address TEXT,
    latitude REAL NOT NULL CHECK(latitude BETWEEN -90 AND 90),
    longitude REAL NOT NULL CHECK(longitude BETWEEN -180 AND 180),
    fee_per_hour INTEGER CHECK(fee_per_hour >= 0),
    capacity INTEGER CHECK(capacity >= 0),
    roof_type TEXT NOT NULL DEFAULT 'unknown' CHECK(roof_type IN ('ground','underground','mixed','unknown')),
    kma_nx INTEGER CHECK(kma_nx > 0),
    kma_ny INTEGER CHECK(kma_ny > 0),
    flood_depth_30y_m REAL CHECK(flood_depth_30y_m >= 0 AND flood_depth_30y_m < 1e308),
    flood_depth_50y_m REAL CHECK(flood_depth_50y_m >= 0 AND flood_depth_50y_m < 1e308),
    flood_depth_80y_m REAL CHECK(flood_depth_80y_m >= 0 AND flood_depth_80y_m < 1e308),
    flood_depth_100y_m REAL CHECK(flood_depth_100y_m >= 0 AND flood_depth_100y_m < 1e308),
    flood_depth_500y_m REAL CHECK(flood_depth_500y_m >= 0 AND flood_depth_500y_m < 1e308),
    CHECK((kma_nx IS NULL) = (kma_ny IS NULL))
) STRICT;
