{{
  config(
    materialized='view',
    schema=var('staging_schema')
  )
}}

with source as (
    select * from {{ source('bronze', var('climate_data_table')) }}
),

staged as (
    select
        -- Primary key
        id,
        
        -- Source system information
        source_system,
        
        -- Timestamps
        ingestion_timestamp,
        created_at,
        
        -- Raw data (JSON)
        raw_data,
        
        -- File metadata
        file_path,
        checksum,
        metadata,
        
        -- Data quality indicators
        case 
            when raw_data is not null and jsonb_typeof(raw_data::jsonb) = 'object' then true
            else false
        end as is_valid_json,
        
        case 
            when source_system in ('satellite', 'ground_station', 'climate_model', 'external_api') then true
            else false
        end as is_valid_source_system,
        
        -- Extract basic metadata
        coalesce(metadata::jsonb->>'file_size', '0')::bigint as file_size_bytes,
        coalesce(metadata::jsonb->>'record_count', '0')::integer as record_count,
        
        -- Row-level metadata
        current_timestamp as _loaded_at,
        'staging' as _data_layer
        
    from source
)

select * from staged
