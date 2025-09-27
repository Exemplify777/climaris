{{
  config(
    materialized='table',
    schema=var('silver_schema'),
    indexes=[
      {'columns': ['location_id'], 'type': 'btree'},
      {'columns': ['timestamp'], 'type': 'btree'},
      {'columns': ['measurement_type'], 'type': 'btree'},
      {'columns': ['latitude', 'longitude'], 'type': 'gist'}
    ]
  )
}}

with bronze_data as (
    select * from {{ ref('stg_bronze_climate_data') }}
    where is_valid_json = true
      and is_valid_source_system = true
),

parsed_measurements as (
    select
        -- Generate unique measurement ID
        md5(concat(
            coalesce(raw_data::jsonb->>'location_id', 'unknown'),
            coalesce(raw_data::jsonb->>'timestamp', 'unknown'),
            coalesce(raw_data::jsonb->>'measurement_type', 'unknown')
        )) as measurement_id,
        
        -- Location information
        coalesce(raw_data::jsonb->>'location_id', 'unknown') as location_id,
        coalesce(raw_data::jsonb->>'latitude', '0')::numeric as latitude,
        coalesce(raw_data::jsonb->>'longitude', '0')::numeric as longitude,
        coalesce(raw_data::jsonb->>'elevation', '0')::numeric as elevation,
        
        -- Measurement data
        coalesce(raw_data::jsonb->>'measurement_type', 'unknown') as measurement_type,
        coalesce(raw_data::jsonb->>'value', '0')::numeric as value,
        coalesce(raw_data::jsonb->>'unit', 'unknown') as unit,
        
        -- Timestamps
        coalesce(raw_data::jsonb->>'timestamp', ingestion_timestamp::text)::timestamp as timestamp,
        
        -- Source information
        source_system,
        
        -- Quality metrics
        case 
            when latitude between -90 and 90 and longitude between -180 and 180 then 1.0
            else 0.0
        end as spatial_quality_score,
        
        case 
            when value is not null and value between -100 and 100 then 1.0
            else 0.0
        end as value_quality_score,
        
        case 
            when timestamp is not null and timestamp > '1900-01-01'::timestamp then 1.0
            else 0.0
        end as temporal_quality_score,
        
        -- Overall quality score
        (
            coalesce(spatial_quality_score, 0) * 0.4 +
            coalesce(value_quality_score, 0) * 0.4 +
            coalesce(temporal_quality_score, 0) * 0.2
        ) as quality_score,
        
        -- Validation status
        case 
            when quality_score >= {{ var('min_quality_score') }} then 'validated'
            else 'failed_validation'
        end as validation_status,
        
        -- Metadata
        raw_data,
        created_at,
        current_timestamp as updated_at
        
    from bronze_data
    where raw_data::jsonb ? 'measurement_type'
      and raw_data::jsonb ? 'value'
),

final as (
    select
        measurement_id,
        location_id,
        measurement_type,
        value,
        unit,
        timestamp,
        latitude,
        longitude,
        elevation,
        source_system,
        quality_score,
        validation_status,
        created_at,
        updated_at
    from parsed_measurements
    where validation_status = 'validated'
      and quality_score >= {{ var('min_quality_score') }}
)

select * from final
