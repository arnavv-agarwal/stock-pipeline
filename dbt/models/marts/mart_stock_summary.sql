with staging as (
    select * from {{ ref('stg_stock_prices') }}
),

final as (
    select
        ticker,
        count(*) as total_trading_days,
        min(trade_date) as first_date,
        max(trade_date) as last_date,
        round(min(close_price)::numeric, 2) as lowest_close,
        round(max(close_price)::numeric, 2) as highest_close,
        round(avg(close_price)::numeric, 2) as avg_close,
        round(avg(volume)::numeric, 0) as avg_daily_volume,
        round(avg(daily_return_pct)::numeric, 4) as avg_daily_return_pct,
        round(stddev(daily_return_pct)::numeric, 4) as volatility
    from staging
    group by ticker
)

select * from final
