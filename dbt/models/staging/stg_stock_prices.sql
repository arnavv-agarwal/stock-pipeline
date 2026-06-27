with source as (
    select * from {{ source('raw', 'stock_prices') }}
),

renamed as (
    select
        id,
        ticker,
        trade_date,
        open_price,
        high_price,
        low_price,
        close_price,
        volume,
        round((close_price - open_price) / open_price * 100, 2) as daily_return_pct,
        round(high_price - low_price, 2) as daily_range,
        loaded_at
    from source
)

select * from renamed
