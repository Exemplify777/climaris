-- Test that all risk scores are within valid range
select *
from {{ ref('gold_climate_risk_indicators') }}
where risk_score < 0 or risk_score > 100

-- Test that confidence levels are within valid range
select *
from {{ ref('gold_climate_risk_indicators') }}
where confidence_level < 0 or confidence_level > 1

-- Test that risk categories match risk scores
select *
from {{ ref('gold_climate_risk_indicators') }}
where (risk_score >= 80 and risk_category != 'extreme')
   or (risk_score >= 60 and risk_score < 80 and risk_category != 'high')
   or (risk_score >= 40 and risk_score < 60 and risk_category != 'medium')
   or (risk_score < 40 and risk_category != 'low')

-- Test that coordinates are within valid ranges
select *
from {{ ref('gold_climate_risk_indicators') }}
where latitude < -90 or latitude > 90
   or longitude < -180 or longitude > 180

-- Test that all risk types are valid
select *
from {{ ref('gold_climate_risk_indicators') }}
where risk_type not in ('drought', 'flood', 'heat_wave', 'storm', 'wildfire')

-- Test that geometry is valid
select *
from {{ ref('gold_climate_risk_indicators') }}
where geometry is null or not st_isvalid(geometry)

-- Test for duplicate risk indicators
select 
    location_id,
    risk_type,
    calculation_date,
    count(*) as count
from {{ ref('gold_climate_risk_indicators') }}
group by location_id, risk_type, calculation_date
having count(*) > 1

-- Test that high-risk indicators have high confidence
select *
from {{ ref('gold_climate_risk_indicators') }}
where risk_score >= 80 and confidence_level < 0.9
