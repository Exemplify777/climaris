{{
  config(
    materialized='table',
    schema=var('gold_schema'),
    indexes=[
      {'columns': ['location_id'], 'type': 'btree'},
      {'columns': ['risk_type'], 'type': 'btree'},
      {'columns': ['risk_category'], 'type': 'btree'},
      {'columns': ['calculation_date'], 'type': 'btree'},
      {'columns': ['geometry'], 'type': 'gist'}
    ]
  )
}}

with silver_measurements as (
    select * from {{ ref('silver_climate_measurements') }}
    where validation_status = 'validated'
      and quality_score >= {{ var('min_quality_score') }}
),

-- Calculate temperature anomalies
temperature_anomalies as (
    select
        location_id,
        latitude,
        longitude,
        elevation,
        avg(value) as avg_temperature,
        stddev(value) as temp_stddev,
        max(value) as max_temperature,
        min(value) as min_temperature,
        count(*) as measurement_count
    from silver_measurements
    where measurement_type = 'temperature'
      and unit = 'celsius'
    group by location_id, latitude, longitude, elevation
),

-- Calculate precipitation anomalies
precipitation_anomalies as (
    select
        location_id,
        avg(value) as avg_precipitation,
        stddev(value) as precip_stddev,
        sum(value) as total_precipitation,
        count(*) as measurement_count
    from silver_measurements
    where measurement_type = 'precipitation'
      and unit = 'mm'
    group by location_id
),

-- Calculate humidity patterns
humidity_patterns as (
    select
        location_id,
        avg(value) as avg_humidity,
        stddev(value) as humidity_stddev,
        count(*) as measurement_count
    from silver_measurements
    where measurement_type = 'humidity'
      and unit = 'percent'
    group by location_id
),

-- Combine all metrics for risk calculation
combined_metrics as (
    select
        t.location_id,
        t.latitude,
        t.longitude,
        t.elevation,
        t.avg_temperature,
        t.temp_stddev,
        t.max_temperature,
        t.min_temperature,
        p.avg_precipitation,
        p.precip_stddev,
        p.total_precipitation,
        h.avg_humidity,
        h.humidity_stddev,
        current_date as calculation_date
    from temperature_anomalies t
    left join precipitation_anomalies p on t.location_id = p.location_id
    left join humidity_patterns h on t.location_id = h.location_id
),

-- Calculate risk scores for different risk types
risk_calculations as (
    select
        *,
        
        -- Drought risk calculation
        case 
            when avg_precipitation < 50 and avg_humidity < 30 then 90
            when avg_precipitation < 100 and avg_humidity < 40 then 70
            when avg_precipitation < 200 and avg_humidity < 50 then 50
            else 20
        end as drought_risk_score,
        
        -- Heat wave risk calculation
        case 
            when avg_temperature > 35 then 90
            when avg_temperature > 30 then 70
            when avg_temperature > 25 then 50
            else 20
        end as heat_wave_risk_score,
        
        -- Flood risk calculation
        case 
            when total_precipitation > 1000 and avg_humidity > 80 then 90
            when total_precipitation > 500 and avg_humidity > 70 then 70
            when total_precipitation > 200 and avg_humidity > 60 then 50
            else 20
        end as flood_risk_score,
        
        -- Storm risk calculation
        case 
            when temp_stddev > 10 and precip_stddev > 50 then 90
            when temp_stddev > 7 and precip_stddev > 30 then 70
            when temp_stddev > 5 and precip_stddev > 20 then 50
            else 20
        end as storm_risk_score,
        
        -- Wildfire risk calculation
        case 
            when avg_temperature > 30 and avg_humidity < 40 and avg_precipitation < 100 then 90
            when avg_temperature > 25 and avg_humidity < 50 and avg_precipitation < 200 then 70
            when avg_temperature > 20 and avg_humidity < 60 and avg_precipitation < 300 then 50
            else 20
        end as wildfire_risk_score
        
    from combined_metrics
),

-- Unpivot risk scores to create individual risk indicators
risk_indicators as (
    select
        location_id,
        latitude,
        longitude,
        elevation,
        'drought' as risk_type,
        drought_risk_score as risk_score,
        case 
            when drought_risk_score >= 80 then 'extreme'
            when drought_risk_score >= 60 then 'high'
            when drought_risk_score >= 40 then 'medium'
            else 'low'
        end as risk_category,
        case 
            when drought_risk_score >= 80 then 0.95
            when drought_risk_score >= 60 then 0.85
            when drought_risk_score >= 40 then 0.70
            else 0.50
        end as confidence_level,
        calculation_date
    from risk_calculations
    
    union all
    
    select
        location_id,
        latitude,
        longitude,
        elevation,
        'heat_wave' as risk_type,
        heat_wave_risk_score as risk_score,
        case 
            when heat_wave_risk_score >= 80 then 'extreme'
            when heat_wave_risk_score >= 60 then 'high'
            when heat_wave_risk_score >= 40 then 'medium'
            else 'low'
        end as risk_category,
        case 
            when heat_wave_risk_score >= 80 then 0.95
            when heat_wave_risk_score >= 60 then 0.85
            when heat_wave_risk_score >= 40 then 0.70
            else 0.50
        end as confidence_level,
        calculation_date
    from risk_calculations
    
    union all
    
    select
        location_id,
        latitude,
        longitude,
        elevation,
        'flood' as risk_type,
        flood_risk_score as risk_score,
        case 
            when flood_risk_score >= 80 then 'extreme'
            when flood_risk_score >= 60 then 'high'
            when flood_risk_score >= 40 then 'medium'
            else 'low'
        end as risk_category,
        case 
            when flood_risk_score >= 80 then 0.95
            when flood_risk_score >= 60 then 0.85
            when flood_risk_score >= 40 then 0.70
            else 0.50
        end as confidence_level,
        calculation_date
    from risk_calculations
    
    union all
    
    select
        location_id,
        latitude,
        longitude,
        elevation,
        'storm' as risk_type,
        storm_risk_score as risk_score,
        case 
            when storm_risk_score >= 80 then 'extreme'
            when storm_risk_score >= 60 then 'high'
            when storm_risk_score >= 40 then 'medium'
            else 'low'
        end as risk_category,
        case 
            when storm_risk_score >= 80 then 0.95
            when storm_risk_score >= 60 then 0.85
            when storm_risk_score >= 40 then 0.70
            else 0.50
        end as confidence_level,
        calculation_date
    from risk_calculations
    
    union all
    
    select
        location_id,
        latitude,
        longitude,
        elevation,
        'wildfire' as risk_type,
        wildfire_risk_score as risk_score,
        case 
            when wildfire_risk_score >= 80 then 'extreme'
            when wildfire_risk_score >= 60 then 'high'
            when wildfire_risk_score >= 40 then 'medium'
            else 'low'
        end as risk_category,
        case 
            when wildfire_risk_score >= 80 then 0.95
            when wildfire_risk_score >= 60 then 0.85
            when wildfire_risk_score >= 40 then 0.70
            else 0.50
        end as confidence_level,
        calculation_date
    from risk_calculations
),

final as (
    select
        -- Generate unique indicator ID
        md5(concat(location_id, risk_type, calculation_date::text)) as indicator_id,
        
        -- Location and risk information
        location_id,
        risk_type,
        risk_score,
        risk_category,
        confidence_level,
        calculation_date,
        
        -- Spatial information
        latitude,
        longitude,
        elevation,
        
        -- Create geometry for spatial analysis
        st_point(longitude, latitude) as geometry,
        
        -- Metadata
        current_timestamp as created_at
        
    from risk_indicators
    where risk_score > 0  -- Only include locations with some risk
)

select * from final
