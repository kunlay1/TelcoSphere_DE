SELECT 
    d.year,
    d.month,
    SUM(f.revenue_cost) as monthly_revenue
FROM gold.fact_daily_usage f
JOIN gold.dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month
ORDER BY d.year, d.month;