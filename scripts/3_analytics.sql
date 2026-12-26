USE uidai_warehouse;

-- Query 1: Detect Potential Bot/Spoofing or Faulty Devices (High Request Volume & Failure Rate)
SELECT 
    device_id,
    state_name,
    COUNT(*) AS total_requests,
    SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS failed_requests,
    ROUND(100.0 * SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct
FROM fact_auth_logs
WHERE device_id != 'UNKNOWN_DEVICE'
GROUP BY device_id, state_name
HAVING COUNT(*) > 50
ORDER BY failure_rate_pct DESC
LIMIT 10;

-- Query 2: Hourly Failure Spike Detection using MySQL Window Functions (LAG)
WITH hourly_stats AS (
    SELECT 
        state_name,
        DATE_FORMAT(auth_timestamp, '%Y-%m-%d %H:00:00') AS hour_bucket,
        COUNT(*) AS total_txns,
        SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS failures
    FROM fact_auth_logs
    GROUP BY state_name, DATE_FORMAT(auth_timestamp, '%Y-%m-%d %H:00:00')
)
SELECT 
    state_name,
    hour_bucket,
    failures,
    LAG(failures) OVER (PARTITION BY state_name ORDER BY hour_bucket) AS prev_hour_failures,
    (CAST(failures AS SIGNED) - CAST(LAG(failures) OVER (PARTITION BY state_name ORDER BY hour_bucket) AS SIGNED)) AS spike_diff
FROM hourly_stats
ORDER BY spike_diff DESC
LIMIT 10;

-- Query 3: Failure Breakdown by Authentication Mode (Fingerprint vs Iris vs OTP)
SELECT 
    auth_mode,
    COUNT(*) AS total_attempts,
    SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS total_failures,
    ROUND(100.0 * SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_pct
FROM fact_auth_logs
GROUP BY auth_mode
ORDER BY failure_pct DESC;
