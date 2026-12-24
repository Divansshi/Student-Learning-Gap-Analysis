-- Right and wrong answers both count here.
SELECT student_id, 100 * avg(CASE WHEN confidence >= 75 THEN 1 ELSE 0 END) AS pct_confident
FROM answers
WHERE confidence IS NOT NULL
  AND answered_at >= DATE '{today}' - INTERVAL 56 DAY
  AND answered_at <  DATE '{today}'
GROUP BY student_id;
