-- Test that all measurements have valid quality scores
select *
from {{ ref('silver_climate_measurements') }}
where quality_score < 0 or quality_score > 1

-- Test that all validated measurements meet quality threshold
select *
from {{ ref('silver_climate_measurements') }}
where validation_status = 'validated' 
  and quality_score < {{ var('min_quality_score') }}

-- Test that coordinates are within valid ranges
select *
from {{ ref('silver_climate_measurements') }}
where latitude < -90 or latitude > 90
   or longitude < -180 or longitude > 180

-- Test that measurement values are within reasonable ranges
select *
from {{ ref('silver_climate_measurements') }}
where measurement_type = 'temperature' and (value < -100 or value > 100)
   or measurement_type = 'humidity' and (value < 0 or value > 100)
   or measurement_type = 'precipitation' and value < 0

-- Test for duplicate measurements
select 
    location_id,
    measurement_type,
    timestamp,
    count(*) as count
from {{ ref('silver_climate_measurements') }}
group by location_id, measurement_type, timestamp
having count(*) > 1
