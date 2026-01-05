SELECT 
    c.country,
    COUNT(DISTINCT c.customer_id) as active_customers
FROM gold.dim_customers c
JOIN gold.dim_subscriptions s ON c.customer_id = s.customer_id
WHERE s.status = 'Active'
GROUP BY c.country
ORDER BY active_customers DESC;