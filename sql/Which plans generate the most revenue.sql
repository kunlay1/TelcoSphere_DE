SELECT 
    p.plan_name,
    COUNT(f.usage_id) as total_usage_days,
    SUM(f.revenue_cost) as total_revenue
FROM gold.fact_daily_usage f
JOIN gold.dim_plans p ON f.plan_id = p.plan_id
GROUP BY p.plan_name
ORDER BY total_revenue DESC;