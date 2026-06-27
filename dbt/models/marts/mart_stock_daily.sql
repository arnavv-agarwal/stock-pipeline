with staging as (
    select * from {{ ref('stg_stock_prices') }}
),

final as (
    select
        ticker,
        trade_date,
        open_price,
        high_price,
        low_price,
        close_price,
        volume,
        daily_return_pct,
        daily_range,
        avg(close_price) over (
            partition by ticker
            order by trade_date
            rows between 6 preceding and current row
        ) as ma_7day,
        avg(close_price) over (
            partition by ticker
            order by trade_date
            rows between 29 preceding and current row
        ) as ma_30day,
        avg(volume) over (
            partition by ticker
            order by trade_date
            rows between 6 preceding and current row
        ) as avg_volume_7day
    from staging
)

select * from final
