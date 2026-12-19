-- 1. Check duplicate-looking or messy station_name values
SELECT
    station_name,
    COUNT(*) AS total_rows,
    COUNT(pm2_5_g_m) AS non_null_pm25,
    ROUND(AVG(pm2_5_g_m), 2) AS avg_pm25
FROM air_quality
WHERE station_name IS NOT NULL
  AND (
      station_name LIKE '%Copy%'
      OR station_name LIKE '%Worli%'
      OR station_name LIKE '%2024%'
  )
GROUP BY station_name
ORDER BY station_name;

-- 2. Missing vs. valid PM2.5 readings by station
SELECT
    station_name,
    COUNT(*) AS total_rows,
    COUNT(pm2_5_g_m) AS valid_pm25_rows,
    COUNT(*) - COUNT(pm2_5_g_m) AS missing_pm25_rows,
    ROUND(100.0 * (COUNT(*) - COUNT(pm2_5_g_m)) / COUNT(*), 2) AS pct_missing_pm25
FROM air_quality
WHERE station_name IS NOT NULL
GROUP BY station_name
ORDER BY pct_missing_pm25 DESC, total_rows DESC;

-- 3. Top 12 stations by average PM2.5 (minimum 10,000 valid readings)
SELECT
    station_name,
    COUNT(pm2_5_g_m) AS valid_readings,
    ROUND(AVG(pm2_5_g_m), 2) AS avg_pm25,
    ROUND(MAX(pm2_5_g_m), 2) AS peak_pm25
FROM air_quality
WHERE station_name IS NOT NULL
  AND pm2_5_g_m IS NOT NULL
GROUP BY station_name
HAVING COUNT(pm2_5_g_m) >= 10000
ORDER BY avg_pm25 DESC
LIMIT 12;

-- 4. PM2.5 severity tier distribution
SELECT
    CASE
        WHEN pm2_5_g_m <= 30 THEN 'Low (<= 30)'
        WHEN pm2_5_g_m <= 60 THEN 'Moderate (30.01 - 60)'
        WHEN pm2_5_g_m <= 100 THEN 'Elevated (60.01 - 100)'
        ELSE 'High (> 100)'
    END AS pm25_tier,
    COUNT(*) AS reading_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_share
FROM air_quality
WHERE pm2_5_g_m IS NOT NULL
GROUP BY pm25_tier
ORDER BY reading_count DESC;

-- 5. Yearly PM2.5 trend across Mumbai
SELECT
    substr(timestamp, 1, 4) AS year,
    COUNT(pm2_5_g_m) AS valid_readings,
    ROUND(AVG(pm2_5_g_m), 2) AS avg_pm25,
    ROUND(MAX(pm2_5_g_m), 2) AS max_pm25
FROM air_quality
WHERE pm2_5_g_m IS NOT NULL
  AND timestamp IS NOT NULL
GROUP BY substr(timestamp, 1, 4)
ORDER BY year;

-- 6. Monthly PM2.5 trend (monsoon vs. post-monsoon spikes)
SELECT
    substr(timestamp, 6, 2) AS month,
    COUNT(pm2_5_g_m) AS valid_readings,
    ROUND(AVG(pm2_5_g_m), 2) AS avg_pm25,
    ROUND(MAX(pm2_5_g_m), 2) AS max_pm25
FROM air_quality
WHERE pm2_5_g_m IS NOT NULL
  AND timestamp IS NOT NULL
GROUP BY substr(timestamp, 6, 2)
ORDER BY month;

-- 7. Hourly PM2.5 pattern (00 to 23)
SELECT
    substr(timestamp, 12, 2) AS hour_of_day,
    COUNT(pm2_5_g_m) AS valid_readings,
    ROUND(AVG(pm2_5_g_m), 2) AS avg_pm25
FROM air_quality
WHERE pm2_5_g_m IS NOT NULL
  AND timestamp LIKE '%:%'
GROUP BY substr(timestamp, 12, 2)
ORDER BY hour_of_day;